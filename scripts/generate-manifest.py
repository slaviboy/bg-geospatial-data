#!/usr/bin/env python3
"""Writes the head release of the packages a folder holds, out of a published manifest that lists more.

    python3 scripts/generate-manifest.py FOLDER --from manifest.json --public-key KEY.pub \\
        --output FOLDER/download/data-<version>

For whoever keeps a part of a release, such as one region on a server of their own. It writes the manifest,
its checksum, the release's information and the documents, and refuses when a file is not the one the
manifest describes or when a package is there without what it needs. It makes no package and does not sign:
the manifest is signed by whoever holds the key its readers trust.

Run it with --help for its arguments; documentation/RELEASES.md says where it fits.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bgdata import tools  # noqa: E402 - found beside this file, wherever it is run from

if __name__ == "__main__":
    sys.exit(tools.generate_manifest(sys.argv[1:]))
