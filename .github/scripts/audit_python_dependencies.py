"""Audit the development and auditor locks with the isolated audit interpreter."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[2] / "keyless-python"


def main() -> int:
    results = [
        subprocess.run(  # noqa: S603 - The interpreter and arguments are fixed.
            [sys.executable, "-m", "pip_audit", "--disable-pip", "-r", lock],
            cwd=PACKAGE_ROOT,
            check=False,
        ).returncode
        for lock in ("requirements-dev.txt", "requirements-audit.txt")
    ]
    return int(any(results))


if __name__ == "__main__":
    sys.exit(main())
