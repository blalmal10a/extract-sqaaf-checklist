#!/usr/bin/env python3
"""Convenience shim — delegates to the installed extract-checklist package."""

import sys
from pathlib import Path

# Allow running from source without installing
_pkg = Path(__file__).resolve().parent / "src"
if _pkg.is_dir():
    sys.path.insert(0, str(_pkg))

from extract_checklist.main import main

if __name__ == "__main__":
    main()
