"""The commands of the public repository's `scripts` folder: each of its files hands over to one function here.

    generate-checksums.py   the SHA-256 of every file of every release in a folder
    verify-packages.py      everything that is wrong with a release, in a folder or at an address
    generate-manifest.py    the head release of the packages a folder holds, out of a manifest that lists more
    check-catalogue.py      whether the catalogue agrees with itself and the documents are written from it

None of them makes a package and none signs. They answer with 0 when all is well, with 1 when something is
wrong with what they were shown, and with 2 when they could not look.

This module is published with the data. It imports nothing of the pipeline but its neighbours.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import contents, contract, documents, published, signature

# What `release-info.json` names as its writer when a head release is written here.
GENERATOR = {"name": "generate-manifest.py", "version": "1"}
CATALOGUE = {
    "sources": "sources.json", "layers": "layer-catalog.json", "datasets": "datasets.json",
    "systems": "coordinate-systems.json", "regions": "regions.json", "context": "context.json",
}
FINE, WRONG, COULD_NOT_LOOK = 0, 1, 2


def _say(out, document: dict) -> None:
    out.write(json.dumps(document, ensure_ascii=False, indent=1) + "\n")


def generate_checksums(arguments: list[str], out=sys.stdout) -> int:
    parser = argparse.ArgumentParser(
        prog="generate-checksums.py",
        description="Writes the SHA-256 of every file of every release in a folder, as sha256sum writes them. "
        "Run `sha256sum --check` on the result from that folder to compare files with it.",
    )
    parser.add_argument("folder", type=Path, help="a folder laid out as releases are: download/<tag>/<file>")
    parser.add_argument(
        "--manifest-of", metavar="TAG",
        help="write only the checksum of this head release's manifest, which is the content of its manifest.sha256",
    )
    options = parser.parse_args(arguments)
    releases = published.Folder(options.folder)
    if options.manifest_of is None:
        lines = published.checksums(options.folder)
        if not lines:
            print(f"{options.folder} holds no release", file=sys.stderr)
            return COULD_NOT_LOOK
        out.write("".join(f"{line}\n" for line in lines))
        return FINE
    manifest = releases.asset(options.manifest_of, published.MANIFEST)
    if not manifest.is_file():
        print(f"{options.manifest_of} has no {published.MANIFEST} in {options.folder}", file=sys.stderr)
        return COULD_NOT_LOOK
    out.write(published.checksum_file(published.digest(manifest)[1]).decode())
    return FINE


def verify_packages(arguments: list[str], out=sys.stdout) -> int:
    parser = argparse.ArgumentParser(
        prog="verify-packages.py",
        description="Reads a release as a stranger would and says everything that is wrong with it: the manifest "
        "against its checksum, its signature and the contract, the documents against the release's information, "
        "and every package against the manifest.",
    )
    parser.add_argument("place", help="a folder laid out as releases are, or the http(s) address releases are downloaded from")
    parser.add_argument(
        "--public-key", type=Path, required=True,
        help="the public key the manifest must be signed with, in PEM. Take it from where you trust it: a key "
        "that comes with the release proves nothing about the release",
    )
    parser.add_argument("--tag", help="the head release to read; the newest when not given")
    parser.add_argument("--head-only", action="store_true", help="read the head release's own files and no package")
    options = parser.parse_args(arguments)
    try:
        public = options.public_key.read_bytes()
        remote = options.place.startswith(("http://", "https://"))
        place = published.Address(options.place) if remote else published.Folder(Path(options.place))
        tag = options.tag or place.latest()
        if tag is None:
            print(f"{options.place} names no newest release", file=sys.stderr)
            return COULD_NOT_LOOK
        problems = published.verify(place, tag, public, packages=not options.head_only)
    except (OSError, published.Unreachable) as error:
        print(str(error), file=sys.stderr)
        return COULD_NOT_LOOK
    _say(out, {"release": tag, "packages": "not read" if options.head_only else "read", "problems": problems})
    return WRONG if problems else FINE


def generate_manifest(arguments: list[str], out=sys.stdout) -> int:
    parser = argparse.ArgumentParser(
        prog="generate-manifest.py",
        description="Writes the head release of the packages a folder holds, out of a published manifest that "
        "lists more: for whoever keeps a part of a release. It writes the manifest, its checksum, the release's "
        "information and the documents. It does not sign: the manifest is signed by whoever holds the key the "
        "readers trust, and the signature is put beside it as manifest.json.sig.",
    )
    parser.add_argument("folder", type=Path, help="a folder that holds packages, laid out as releases are: download/<release>/<file>")
    parser.add_argument("--from", dest="source", type=Path, required=True, help="the published manifest that lists the packages")
    parser.add_argument("--public-key", type=Path, required=True, help="the public key, in PEM, of whoever will sign the manifest")
    parser.add_argument("--output", type=Path, required=True, help="the folder to write the head release's files into")
    options = parser.parse_args(arguments)
    try:
        source = json.loads(options.source.read_bytes())
        key = signature.key_id(options.public_key.read_bytes())
    except (OSError, ValueError, signature.SigningError) as error:
        print(str(error), file=sys.stderr)
        return COULD_NOT_LOOK
    manifest, problems = published.held(source, published.Folder(options.folder))
    if problems:
        _say(out, {"problems": problems})
        return WRONG
    files = published.head_files(manifest, key, GENERATOR)
    options.output.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (options.output / name).write_bytes(content)
    _say(out, {
        "release": published.head_tag(manifest["datasetVersion"]),
        "packages": len(manifest["packages"]),
        "left_out": len(source["packages"]) - len(manifest["packages"]),
        "written": sorted(files),
        "to_do": f"sign {published.MANIFEST} with the key whose id is {key} and put the signature beside it as {published.SIGNATURE}",
    })
    return FINE


def read_catalogue(folder: Path) -> dict:
    return {name: json.loads((Path(folder) / file).read_text(encoding="utf-8")) for name, file in CATALOGUE.items()}


def catalogue_problems(catalogue: dict) -> list[str]:
    """Where the catalogue disagrees with itself: a name used twice, or a dataset made of what is not listed."""
    problems = []
    for what, entries, key in (
        ("source", catalogue["sources"], "id"), ("layer", catalogue["layers"], "id"),
        ("dataset", catalogue["datasets"], "id"), ("coordinate system", catalogue["systems"], "code"),
        ("layer", catalogue["context"], "layer"),
    ):
        names = [entry[key] for entry in entries]
        problems += [f"{what} {name} is listed more than once" for name in sorted({name for name in names if names.count(name) > 1})]
    sources = {source["id"]: source for source in catalogue["sources"]}
    layers = {layer["id"]: layer for layer in catalogue["layers"]}
    systems = {system["code"] for system in catalogue["systems"]}
    for dataset in catalogue["datasets"]:
        name = f"dataset {dataset['id']}"
        problems += [f"{name}: source {source} is not in the catalogue" for source in dataset["sourceIds"] if source not in sources]
        for layer in dataset["layers"]:
            if layer not in layers:
                problems.append(f"{name}: layer {layer} is not in the catalogue")
            elif layers[layer]["type"] != dataset["type"]:
                problems.append(f"{name}: layer {layer} is {layers[layer]['type']} data, the dataset is {dataset['type']}")
        if dataset["format"] not in contract.FORMATS.get(dataset["type"], ()):
            problems.append(f"{name}: {dataset['type']} data does not come as {dataset['format']}")
        if dataset["coordinateSystem"] not in systems:
            problems.append(f"{name}: its coordinate system {dataset['coordinateSystem']} is not in the catalogue")
    spread = [layer for layer in layers if sum(layer in dataset["layers"] for dataset in catalogue["datasets"]) != 1]
    problems += [f"layer {layer} belongs to no dataset, or to more than one" for layer in spread]
    if catalogue["regions"]["grid"]["coordinateSystem"] not in systems:
        problems.append(f"the grid's coordinate system {catalogue['regions']['grid']['coordinateSystem']} is not in the catalogue")
    return problems + _self_description_problems(catalogue)


def _self_description_problems(catalogue: dict) -> list[str]:
    """Where packages that say of themselves what they are would say what they must not, or nothing."""
    problems = []
    sources = {source["id"]: source for source in catalogue["sources"]}
    entries = {entry["layer"]: entry for entry in catalogue["context"]}
    told = set()
    for dataset in catalogue["datasets"]:
        if dataset["type"] not in contract.OF_ONE_SOURCE:
            continue
        if (len(dataset["layers"]), len(dataset["sourceIds"])) != (1, 1):
            problems.append(f"dataset {dataset['id']}: {dataset['type']} data comes one layer and one source to a package")
            continue
        (layer,), (source,) = dataset["layers"], dataset["sourceIds"]
        told.add(layer)
        if layer not in entries or source not in sources:
            problems.append(f"dataset {dataset['id']}: {CATALOGUE['context']} or {CATALOGUE['sources']} does not say what its packages are")
            continue
        problems += [f"layer {layer}: {problem}" for problem in contract.schema_problems(contents.about_of(entries[layer], sources[source]), "about")]
        form = (dataset["type"], dataset["format"])
        for name, forms, check in (
            ("values", contents.GRIDS, lambda values: contents.values_problems(contents.expanded(values))), ("shapes", contents.SHAPES, contents.shapes_problems),
        ):
            said = name in entries[layer]
            if said != (form in forms):
                problems.append(f"layer {layer}: {CATALOGUE['context']} {'tells' if said else 'does not tell'} what its {name} are, and it comes as {dataset['format']}")
            elif said:
                problems += [f"layer {layer}: {name}: {problem}" for problem in check(entries[layer][name])]
    return problems + [f"layer {layer}: {CATALOGUE['context']} tells of it, and no dataset holds it" for layer in entries if layer not in told]


def check_catalogue(arguments: list[str], out=sys.stdout) -> int:
    parser = argparse.ArgumentParser(
        prog="check-catalogue.py",
        description="Checks that the catalogue agrees with itself and that DATA_SOURCES.md, DATA_LICENCES.md and "
        "ATTRIBUTION.md are what is written from it.",
    )
    parser.add_argument("repository", type=Path, help="the folder that holds catalog/ and the three documents")
    parser.add_argument("--write", action="store_true", help="write the three documents from the catalogue")
    options = parser.parse_args(arguments)
    try:
        catalogue = read_catalogue(options.repository / "catalog")
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return COULD_NOT_LOOK
    problems = catalogue_problems(catalogue)
    if not problems:
        written = documents.write_for_catalogue(catalogue["sources"], catalogue["layers"], catalogue["datasets"])
        for name, content in written.items():
            place = options.repository / name
            if options.write:
                place.write_bytes(content)
            elif not place.is_file() or place.read_bytes() != content:
                problems.append(f"{name} is not what the catalogue says: write it again with --write")
    _say(out, {"problems": problems})
    return WRONG if problems else FINE
