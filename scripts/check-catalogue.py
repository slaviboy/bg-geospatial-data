#!/usr/bin/env python3
"""Checks that the catalogue agrees with itself and that the three documents are written from it.

    python3 scripts/check-catalogue.py .
    python3 scripts/check-catalogue.py . --write

DATA_SOURCES.md, DATA_LICENCES.md and ATTRIBUTION.md are never edited by hand: change catalog/, then write
them again with --write.

Run it with --help for its arguments.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bgdata import tools  # noqa: E402 - found beside this file, wherever it is run from

if __name__ == "__main__":
    sys.exit(tools.check_catalogue(sys.argv[1:]))
