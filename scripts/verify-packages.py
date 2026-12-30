#!/usr/bin/env python3
"""Reads a release as a stranger would and says everything that is wrong with it.

    python3 scripts/verify-packages.py https://github.com/slaviboy/bg-geospatial-data/releases --public-key KEY.pub
    python3 scripts/verify-packages.py FOLDER --public-key KEY.pub [--tag data-2027.01.1] [--head-only]

It answers with 0 when the release is sound, with 1 when something is wrong with it, and with 2 when it
could not look.

Run it with --help for its arguments; documentation/RELEASES.md says where it fits.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bgdata import tools  # noqa: E402 - found beside this file, wherever it is run from

if __name__ == "__main__":
    sys.exit(tools.verify_packages(sys.argv[1:]))
