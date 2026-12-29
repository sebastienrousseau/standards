# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Developer tasks. `make check` is the single gate: it runs every check CI
# runs except the external link check (make linkcheck, which needs the
# network and lychee). The install contract lives in GNUmakefile.

UV       ?= uv
RUN      := $(UV) run --frozen
NPX      ?= npx --yes
MDLINT   := markdownlint-cli2@0.24.2
VERSION  := $(shell sed -n 's/^version = "\(.*\)"/\1/p' pyproject.toml)
BUILD    := build
SHELLS   := bash zsh fish
PYTHON   ?= python3

.PHONY: help check lint fmt test bench fuzz fuzz-atheris smoke docs docs-workers linkcheck api audit man completions \
        zipapp templates dist reproducible sbom demo clean

help: ## List the tasks
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

check: lint test bench fuzz smoke docs api audit reproducible ## Run every gate CI runs
	@echo "make check: all gates passed"

lint: ## Lint and format checks, complexity, spelling, Markdown, REUSE, workflows, docs
	$(RUN) ruff check .
	$(RUN) ruff format --check .
	$(RUN) python scripts/check_complexity.py
	$(RUN) python scripts/check_docs.py
	$(RUN) python scripts/check_plan.py docs/IMPLEMENTATION-PLAN.md
	$(RUN) python scripts/check_lock.py
	$(RUN) python scripts/check_names.py
	$(RUN) codespell
	$(RUN) reuse lint --quiet
	$(NPX) $(MDLINT)
	actionlint
	@! grep -n "—" README.md CHANGELOG.md AGENTS.md DIAGRAM-STANDARD.md GEMINI.md IMPLEMENTATION-PLAN-TEMPLATE.md MCP-SERVER-STANDARD.md PR-TEMPLATE.md README-TEMPLATE.md REPO-STANDARD.md WEBSITE-STANDARD.md || { echo "em dash found"; exit 1; }

fmt: ## Format the Python sources
	$(RUN) ruff check --fix .
	$(RUN) ruff format .

test: ## Unit tests with the coverage gate
	$(RUN) coverage run -m pytest tests
	$(RUN) coverage report

bench: ## Time and memory budgets for standards-sync --check and the plan linter
	$(RUN) python scripts/bench.py

smoke: ## End-to-end run of the command with the standard library only (PYTHON=python3.9 for the floor)
	$(PYTHON) tests/smoke.py

fuzz: ## Property-based fuzzing with the regression corpus
	$(RUN) pytest fuzz

FUZZ_RUNS ?= 200000

fuzz-atheris: ## Coverage-guided fuzzing with Atheris (Linux x86-64, Python 3.12-3.14)
	rm -rf $(BUILD)/corpus && mkdir -p $(BUILD) && cp -R fuzz/corpus $(BUILD)/corpus
	$(RUN) python fuzz/fuzz_atheris.py -runs=$(FUZZ_RUNS) $(BUILD)/corpus

docs: ## Build the manual with warnings as errors, then check every page
	$(RUN) zensical build --strict --clean
	rm -rf $(BUILD)/site && mkdir -p $(BUILD) && mv site $(BUILD)/site
	$(RUN) python scripts/check_docs.py --site $(BUILD)/site

docs-workers: docs ## Lay the manual out for Workers, under standards/ as the route serves it
	rm -rf $(BUILD)/workers && mkdir -p $(BUILD)/workers
	cp -R $(BUILD)/site $(BUILD)/workers/standards

REMAP := --remap 'https://raw.githubusercontent.com/sebastienrousseau/standards/main/(.*) file://$(CURDIR)/$$1' \
         --remap 'https://github.com/sebastienrousseau/standards/blob/main/(.*) file://$(CURDIR)/$$1' \
         --remap 'https://sebastienrousseau.com/standards/(.*) file://$(CURDIR)/$(BUILD)/site/$$1'

# lychee does not ask again when a site answers 502, as the AUR did for a moment
# on 2026-12-29. A link that is broken a minute later as well still fails.
LYCHEE = lychee $(REMAP) '*.md' 'docs/**/*.md' '$(BUILD)/site/**/*.html'
LINK_WAIT = 60

linkcheck: docs ## Check every link in the docs and the built manual (network; config in lychee.toml)
	$(LYCHEE) || { echo "linkcheck: asking again in $(LINK_WAIT) s"; sleep $(LINK_WAIT); $(LYCHEE); }

api: ## Fail on a breaking change to standards_sync's public API since the last release
	$(RUN) python scripts/check_api.py

audit: ## Advisory audit of every locked dependency, by hash
	@mkdir -p $(BUILD)
	$(UV) export --frozen --no-emit-project --format requirements.txt --output-file $(BUILD)/requirements.txt
	$(RUN) pip-audit --strict --disable-pip --require-hashes --vulnerability-service osv -r $(BUILD)/requirements.txt

man: ## Generate the manpage from the argument parser
	@mkdir -p $(BUILD)/man
	PYTHONPATH=src $(RUN) argparse-manpage --module standards_sync.cli --function build_parser --prog standards-sync \
	  --project-name standards --version $(VERSION) --author "Sebastien Rousseau" \
	  --manual-title "standards-sync manual" --description "keep the code standards in sync" \
	  --url https://github.com/sebastienrousseau/standards --output $(BUILD)/man/standards-sync.1

completions: ## Generate bash, zsh and fish completions from the argument parser
	@mkdir -p $(BUILD)/completions
	@for sh in $(SHELLS); do \
	  PYTHONPATH=src $(RUN) shtab --shell=$$sh --prog standards-sync standards_sync.cli.build_parser \
	    > $(BUILD)/completions/standards-sync.$$sh || exit 1; \
	done

zipapp: ## Build the single-file command, build/standards-sync, from the package (standard library only)
	$(PYTHON) scripts/build_zipapp.py --out $(BUILD)/standards-sync

templates: ## Copy the canonical PR template to where GitHub reads it
	cp PR-TEMPLATE.md .github/pull_request_template.md

dist: ## Build the wheel and sdist
	$(UV) build --out-dir dist

reproducible: ## Build twice and require byte-identical artifacts (wheel, sdist, zipapp)
	rm -rf $(BUILD)/repro-a $(BUILD)/repro-b
	SOURCE_DATE_EPOCH=$$(git log -1 --format=%ct) $(UV) build -q --out-dir $(BUILD)/repro-a
	SOURCE_DATE_EPOCH=$$(git log -1 --format=%ct) $(UV) build -q --out-dir $(BUILD)/repro-b
	SOURCE_DATE_EPOCH=$$(git log -1 --format=%ct) $(PYTHON) scripts/build_zipapp.py --out $(BUILD)/repro-a/standards-sync
	SOURCE_DATE_EPOCH=$$(git log -1 --format=%ct) $(PYTHON) scripts/build_zipapp.py --out $(BUILD)/repro-b/standards-sync
	cd $(BUILD)/repro-a && shasum -a 256 * > ../repro-a.sha256
	cd $(BUILD)/repro-b && shasum -a 256 * > ../repro-b.sha256
	diff $(BUILD)/repro-a.sha256 $(BUILD)/repro-b.sha256
	@echo "reproducible: both builds byte-identical"

sbom: ## CycloneDX SBOM of the locked dependency tree
	@mkdir -p $(BUILD)
	$(UV) export --frozen --format cyclonedx1.5 --output-file $(BUILD)/standards-sync.cdx.json

demo: ## Re-render .github/demo.gif from .github/demo.tape (needs vhs)
	vhs .github/demo.tape

clean: ## Remove build output
	rm -rf $(BUILD) dist site .coverage .pytest_cache .hypothesis .ruff_cache
