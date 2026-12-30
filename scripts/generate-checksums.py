#!/usr/bin/env python3
"""Writes the SHA-256 of every file of every release in a folder, as sha256sum writes them.

    python3 scripts/generate-checksums.py FOLDER > SHA256SUMS
    python3 scripts/generate-checksums.py FOLDER --manifest-of data-2027.01.1

FOLDER is laid out as releases are: download/<tag>/<file>. The first form lists every file;
`sha256sum --check SHA256SUMS`, run in FOLDER, compares the files with the list. The second writes the one line
that is the content of that release's manifest.sha256.

Run it with --help for its arguments; documentation/RELEASES.md says where it fits.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bgdata import tools  # noqa: E402 - found beside this file, wherever it is run from

if __name__ == "__main__":
    sys.exit(tools.generate_checksums(sys.argv[1:]))
