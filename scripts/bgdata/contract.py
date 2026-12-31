"""The contract between whoever builds a release and whoever reads one.

Three documents describe a release: `manifest.json`, `release-info.json`, and each package's entry within the
manifest. Their shape is in the JSON Schemas of the `schema` folder, and so is that of the three documents
that some packages carry inside (`contents.py`). What a schema cannot say is checked here: that the documents
agree with themselves. Every release is checked with `check_manifest` before it is written, so no reader meets a
manifest that this module would refuse.

This module is published with the data, for anyone to check a release with: it imports nothing of the
pipeline but its neighbours, and finds the schemas in the nearest `schema` folder above itself.
"""

from __future__ import annotations

import json
import re
from functools import cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from . import documents

SCHEMAS = {
    "manifest": "manifest.schema.json", "package": "package.schema.json", "release-info": "release-info.schema.json",
    "about": "about.schema.json", "values": "values.schema.json", "shapes": "shapes.schema.json",
}


def schema_directory(start: Path = Path(__file__)) -> Path:
    """The folder of the schemas: `schema`, in the nearest folder above this file that has one."""
    for folder in Path(start).resolve().parents:
        if (folder / "schema" / SCHEMAS["manifest"]).is_file():
            return folder / "schema"
    raise FileNotFoundError(f"no folder above {start} holds schema/{SCHEMAS['manifest']}")


SCHEMA_VERSION = 1

# Which file format a kind of data comes in, and how a file's name ends.
FORMATS = {"cadastre": {"gpkg"}, "basemap": {"mbtiles"}, "terrain": {"mbtiles"}, "imagery": {"mbtiles"}, "context": {"gpkg", "mbtiles"}}
SUFFIXES = {"none": "", "gzip": ".gz"}
# Kinds of data of which each package holds one layer, made from one source: their sources come under different
# terms, and what the terms of one ask for must not come to rest on the data of another.
OF_ONE_SOURCE = ("context", "imagery")
# GitHub accepts a thousand assets in a release; a release is planned well short of that.
MOST_ASSETS_IN_A_RELEASE = 900
# GitHub accepts an asset of up to 2 GiB; a package is kept to half of that, so that a download that fails
# is not a day's work lost.
MOST_BYTES_IN_AN_ASSET = 1 << 30


class ContractError(ValueError):
    """A document breaks the contract. `problems` lists every breach found, not only the first."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems


@cache
def _validators() -> dict[str, Draft202012Validator]:
    folder = schema_directory()
    schemas = {name: json.loads((folder / file).read_text(encoding="utf-8")) for name, file in SCHEMAS.items()}
    registry = Registry().with_resources((schema["$id"], Resource.from_contents(schema)) for schema in schemas.values())
    for schema in schemas.values():
        Draft202012Validator.check_schema(schema)
    return {name: Draft202012Validator(schema, registry=registry) for name, schema in schemas.items()}


def schema_problems(document: Any, schema: str) -> list[str]:
    """Where a document departs from its schema, each as "place: what is wrong", in the order of the document."""
    errors = sorted(_validators()[schema].iter_errors(document), key=lambda error: [str(part) for part in error.absolute_path])
    return [f"{'/'.join(str(part) for part in error.absolute_path) or '(document)'}: {error.message}" for error in errors]


def serialise(document: Any) -> bytes:
    """A document's bytes as published: UTF-8, one property a line, the order it was built in, a final newline.

    The signature and the checksum are of these bytes, so a document is written once and never re-formatted.
    """
    return (json.dumps(document, ensure_ascii=False, indent=1, allow_nan=False) + "\n").encode("utf-8")


_VERSION = re.compile(r"[0-9]{4}\.[0-9]{2}\.[0-9]+")


def is_version(text: str) -> bool:
    """A version is a year, a month and a number: 2026.12.1."""
    return _VERSION.fullmatch(text) is not None


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def _repeated(values: list[Any]) -> list[Any]:
    seen: set[Any] = set()
    twice: list[Any] = []
    for value in values:
        if value in seen and value not in twice:
            twice.append(value)
        seen.add(value)
    return twice


def _out_of_order(bounds: list[float]) -> bool:
    west, south, east, north = bounds
    return west > east or south > north


def _held_twice(packages: list[dict]) -> list[str]:
    """Where two packages hold the same tiles, and nothing says which of them is to be drawn: they are of the same layers
    and the same cell, zooms of the one are zooms of the other, and they are not two figures of one source."""
    alike: dict[tuple, list[dict]] = {}
    for package in packages:
        if "zoom" in package:
            cell = package["cell"]
            where = None if cell is None else (cell["z"], cell["x"], cell["y"])
            alike.setdefault((package["type"], tuple(sorted(package["layers"])), where, package.get("statistic")), []).append(package)
    problems = []
    for its in alike.values():
        deepest, *others = sorted(its, key=lambda package: (package["zoom"]["min"], package["id"]))
        for package in others:
            if package["zoom"]["min"] <= deepest["zoom"]["max"]:
                problems.append(f"packages {deepest['id']} and {package['id']} hold the same tiles")
            if package["zoom"]["max"] > deepest["zoom"]["max"]:
                deepest = package
    return problems


def _cycle(dependencies: dict[str, list[str]]) -> list[str] | None:
    """A chain of packages each needing the next and the last needing the first, if there is one."""
    finished: set[str] = set()

    def visit(package: str, chain: list[str]) -> list[str] | None:
        if package in chain:
            return chain[chain.index(package):] + [package]
        if package in finished:
            return None
        for needed in dependencies.get(package, []):
            found = visit(needed, chain + [package])
            if found:
                return found
        finished.add(package)
        return None

    for package in dependencies:
        found = visit(package, [])
        if found:
            return found
    return None


def _ascending(regions: str) -> bool:
    """Whether numbers and ranges such as `1-12,45` go up all the way. Then none is told twice."""
    numbers = [int(number) for number in re.findall("[0-9]+", regions)]
    return all(one < other for one, other in zip(numbers, numbers[1:]))


def refusal(source: dict, distribution: str) -> str | None:
    """Why data of this source cannot be part of such a release, if it cannot."""
    right = source["redistribution"]
    if right == "prohibited":
        return f"source {source['id']} may not be redistributed and cannot be part of any release"
    if distribution != "public":
        return None
    if right not in documents.GIVEN_OUT:
        return f"source {source['id']} has no verified right of redistribution and cannot be part of a public release"
    if right == documents.UNCONFIRMED and not source.get("notes", "").strip():
        return (
            f"source {source['id']}: its publisher has not confirmed that it may be passed on, "
            "and its notes do not say why it is given out"
        )
    return None


def manifest_problems(manifest: Any) -> list[str]:
    """Everything wrong with a manifest. An empty list means that a reader may be given it."""
    problems = schema_problems(manifest, "manifest")
    if problems:
        return problems  # the checks below read properties the schema has just found missing or misshapen

    sources = {source["id"]: source for source in manifest["sources"]}
    systems = {system["code"] for system in manifest["coordinateSystems"]}
    layers = {layer["id"]: layer for layer in manifest["layers"]}
    packages = {package["id"]: package for package in manifest["packages"]}
    withdrawn = {layer["id"]: one["since"] for one in manifest.get("withdrawn", []) for layer in one["layers"]}
    for what, values in (
        ("source", [source["id"] for source in manifest["sources"]]),
        ("layer", [layer["id"] for layer in manifest["layers"]]),
        ("withdrawn layer", [layer["id"] for one in manifest.get("withdrawn", []) for layer in one["layers"]]),
        ("coordinate system", [system["code"] for system in manifest["coordinateSystems"]]),
        ("package", [package["id"] for package in manifest["packages"]]),
        ("settlement", [settlement["ekatte"] for settlement in manifest["settlements"]]),
        ("asset", [f"{package['release']}/{package['file']}" for package in manifest["packages"]]),
    ):
        problems += [f"{what} {value} occurs more than once" for value in _repeated(values)]

    for source in manifest["sources"]:
        refused = refusal(source, manifest["distribution"])
        if refused is not None:
            problems.append(refused)
        elif manifest["distribution"] == "public" and source["retrievedAt"] is None:
            problems.append(f"source {source['id']}: a public release says of every source when it was retrieved")

    # Whoever reads this deletes what is withdrawn. A release that has it all the same would have it fetched again.
    problems += [f"layer {layer} is withdrawn, and is in the release" for layer in withdrawn if layer in layers]
    problems += [
        f"layer {layer} is withdrawn since {since}, and the release is of {manifest['generatedAt']}"
        for layer, since in withdrawn.items() if since > manifest["generatedAt"]
    ]

    for package in manifest["packages"]:
        name = f"package {package['id']}"
        if package["format"] not in FORMATS[package["type"]]:
            problems.append(f"{name}: {package['type']} data does not come as {package['format']}")
        ending = f".{package['format']}{SUFFIXES[package['compression']]}"
        if not package["file"].endswith(ending):
            problems.append(f"{name}: the file's name does not end in {ending}")
        if package["compression"] == "none" and (
            package["sizeBytes"] != package["uncompressedSizeBytes"] or package["sha256"] != package["uncompressedSha256"]
        ):
            problems.append(f"{name}: an uncompressed file has one size and one checksum")
        if package["sizeBytes"] > MOST_BYTES_IN_AN_ASSET:
            problems.append(f"{name}: {package['sizeBytes']} bytes are more than the {MOST_BYTES_IN_AN_ASSET} an asset may have")
        if version_key(package["version"]) > version_key(manifest["datasetVersion"]):
            problems.append(f"{name}: version {package['version']} is later than the dataset's")
        if _out_of_order(package["bounds"]):
            problems.append(f"{name}: the bounds' edges are out of order")
        if "crs" in package and package["crs"] not in systems:
            problems.append(f"{name}: its coordinate system {package['crs']} is not among the manifest's")
        cell = package["cell"]
        if cell is not None and not (cell["x"] < 1 << cell["z"] and cell["y"] < 1 << cell["z"]):
            problems.append(f"{name}: there is no cell {cell['x']}, {cell['y']} at zoom {cell['z']}")
        zoom = package.get("zoom")
        if zoom is not None:
            if zoom["min"] > zoom["max"]:
                problems.append(f"{name}: the zoom levels are out of order")
            if cell is not None and zoom["min"] < cell["z"]:
                problems.append(f"{name}: a tile of zoom {zoom['min']} is larger than the cell of zoom {cell['z']}")
        for layer in package["layers"]:
            if layer not in layers:
                problems.append(f"{name}: layer {layer} is not in the layer catalogue")
            elif layers[layer]["type"] != package["type"]:
                problems.append(f"{name}: layer {layer} is {layers[layer]['type']} data, the package is {package['type']}")
        if package["type"] in OF_ONE_SOURCE and (len(package["layers"]), len(package["sourceIds"])) != (1, 1):
            problems.append(f"{name}: {package['type']} data comes one layer and one source to a package")
        unknown = [source for source in package["sourceIds"] if source not in sources]
        problems += [f"{name}: source {source} is not among the manifest's sources" for source in unknown]
        if not unknown:
            used = [sources[source] for source in package["sourceIds"]]
            if sorted(package["licences"]) != sorted({source["licence"]["name"] for source in used}):
                problems.append(f"{name}: the licences are not those of its sources")
            owed = [source["attribution"] for source in used if source["attributionRequired"]]
            problems += [f"{name}: the attribution \"{line}\" is missing" for line in owed if line not in package["attribution"]]
        for needed in package["dependencies"]:
            if needed == package["id"]:
                problems.append(f"{name}: depends on itself")
            elif needed not in packages:
                problems.append(f"{name}: depends on {needed}, which is not in the manifest")

    # One that occurs twice was reported above.
    problems += _held_twice(list(packages.values()))
    cycle = _cycle({package["id"]: package["dependencies"] for package in manifest["packages"]})
    if cycle and len(cycle) > 2:  # a package that needs itself was reported above
        problems.append(f"packages depend on each other in a circle: {' -> '.join(cycle)}")

    for settlement in manifest["settlements"]:
        name = f"settlement {settlement['ekatte']}"
        if _out_of_order(settlement["bounds"]):
            problems.append(f"{name}: the bounds' edges are out of order")
        problems += [f"{name}: package {package} is not in the manifest" for package in settlement["packages"] if package not in packages]
        regions = settlement.get("regions")
        if regions is not None and len(regions) != len(settlement["packages"]):
            problems.append(f"{name}: {len(regions)} packages have their regions told, and it is in {len(settlement['packages'])}")
        problems += [f"{name}: the regions {text} are not in ascending order" for text in regions or [] if not _ascending(text)]

    per_release: dict[str, int] = {}
    for package in manifest["packages"]:
        per_release[package["release"]] = per_release.get(package["release"], 0) + 1
    problems += [
        f"release {tag} would hold {count} assets, more than {MOST_ASSETS_IN_A_RELEASE}"
        for tag, count in sorted(per_release.items()) if count > MOST_ASSETS_IN_A_RELEASE
    ]
    return problems


def check_manifest(manifest: Any) -> None:
    problems = manifest_problems(manifest)
    if problems:
        raise ContractError(problems)


def release_info_problems(info: Any, manifest: Any, manifest_bytes: bytes, sha256: str) -> list[str]:
    """Everything wrong with the document written beside a manifest, given that manifest and its bytes."""
    problems = schema_problems(info, "release-info")
    if problems:
        return problems
    for name in ("datasetVersion", "generatedAt", "distribution"):
        if info[name] != manifest[name]:
            problems.append(f"{name} is {info[name]} here and {manifest[name]} in the manifest")
    if info["manifest"]["sizeBytes"] != len(manifest_bytes) or info["manifest"]["sha256"] != sha256:
        problems.append("the manifest's size or checksum is not that of the manifest")
    expected: dict[str, list[int]] = {}
    for package in manifest["packages"]:
        entry = expected.setdefault(package["release"], [0, 0])
        entry[0] += 1
        entry[1] += package["sizeBytes"]
    listed = {release["tag"]: [release["assets"], release["sizeBytes"]] for release in info["releases"]}
    if listed != expected or len(listed) != len(info["releases"]):
        problems.append("the releases listed are not those the manifest's packages point to")
    totals = {
        "packages": len(manifest["packages"]),
        "sizeBytes": sum(package["sizeBytes"] for package in manifest["packages"]),
        "uncompressedSizeBytes": sum(package["uncompressedSizeBytes"] for package in manifest["packages"]),
    }
    if info["totals"] != totals:
        problems.append("the totals are not those of the manifest's packages")
    # What the documents say is not checked here: they are worded by whoever built the release, at the time.
    # Their sizes and checksums are listed, and whoever reads the release checks the files against those.
    if sorted(one["file"] for one in info["documents"]) != sorted(documents.NAMES):
        problems.append("the documents listed are not the three a release carries, each once")
    return problems


def check_release_info(info: Any, manifest: Any, manifest_bytes: bytes, sha256: str) -> None:
    problems = release_info_problems(info, manifest, manifest_bytes, sha256)
    if problems:
        raise ContractError(problems)
