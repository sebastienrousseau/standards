#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Build the single-file standards-sync command: a zipapp of src/standards_sync.

`make install`, the release's `standards-sync` asset and the distribution
packages install this one executable file (docs/adr/0006). Two builds of one
commit are byte-identical: entries are sorted, stored uncompressed (so the
bytes do not depend on the builder's zlib), owned by no one, mode 0644, and
dated SOURCE_DATE_EPOCH, or 1980-01-01, the earliest date a ZIP entry holds.
"""

from __future__ import annotations

import argparse
import io
import os
import sys
import time
import zipapp
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src" / "standards_sync"
INTERPRETER = "/usr/bin/env python3"
MAIN = "import sys\n\nfrom standards_sync.cli import main\n\nsys.exit(main())\n"
ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)


def _entry(name: str, date_time: tuple[int, ...]) -> zipfile.ZipInfo:
    """A ZIP entry with fixed metadata: Unix, a regular file, mode 0644."""
    info = zipfile.ZipInfo(name, date_time)
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    return info


def archive(package: Path, epoch: int) -> bytes:
    """The ZIP of `package` and a __main__.py that runs its command line."""
    date_time = max(tuple(time.gmtime(epoch)[:6]), ZIP_EPOCH)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as zf:
        zf.writestr(_entry("__main__.py", date_time), MAIN)
        for path in sorted(package.rglob("*.py")):
            zf.writestr(_entry(path.relative_to(package.parent).as_posix(), date_time), path.read_bytes())
    return buffer.getvalue()


def build(out: Path, epoch: int, package: Path = PACKAGE) -> Path:
    """Write the executable zipapp to `out`, with a python3 shebang, mode 0755."""
    out.parent.mkdir(parents=True, exist_ok=True)
    zipapp.create_archive(io.BytesIO(archive(package, epoch)), out, interpreter=INTERPRETER)
    out.chmod(0o755)
    return out


def main(argv: list[str] | None = None) -> int:
    """Build the zipapp where --out says, dated SOURCE_DATE_EPOCH."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "build" / "standards-sync", help="the file to write")
    args = parser.parse_args(argv)
    print(build(args.out, int(os.environ.get("SOURCE_DATE_EPOCH", "0"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
