# The releases, as published

For every dataset version, the files of its head release as they were published, in the layout they are
downloaded in:

    download/data-<version>/manifest.json
    download/data-<version>/manifest.json.gz
    download/data-<version>/manifest.sha256
    download/data-<version>/manifest.json.sig
    download/data-<version>/release-info.json
    download/data-<version>/DATA_SOURCES.md
    download/data-<version>/DATA_LICENCES.md
    download/data-<version>/ATTRIBUTION.md
    latest                                        one line: the tag of the newest release

They are kept here so that what a release said can be read and compared long after, without downloading
anything. The packages themselves are not here: they are assets of the releases the manifest names.

`scripts/verify-packages.py releases --public-key KEY.pub --head-only` checks what is tracked here, and the
same command without `--head-only`, given the address of the releases instead of this folder, checks the
packages as well.
