"""A release as it is published: where its files are, what its head holds, and how a stranger checks it.

Where things are
----------------
Releases are kept under one folder or at one address, laid out as a code host lays out its releases:

    download/<tag>/<file>        every asset of every release, old ones included
    latest                       in a folder: one line, the tag of the newest release
    latest/download/<file>       at an address: that file of the newest release

A dataset version has a head release, `data-<version>`. It holds `manifest.json`, the same as a gzip file,
`manifest.sha256`, `manifest.json.sig`, `release-info.json` and three documents for people: where the data comes
from, under which terms, and whom to credit. Packages are in releases of their own, and the manifest says in
which: a package's address is `download/<release>/<file>`.

What is checked against what
----------------------------
The signature is of the manifest's bytes, as they are and not as they are packed. The manifest names every
package with its size and checksum. So one public key, held by whoever reads, decides whether the manifest and
its packages are those that the builder of the release made. The release's information names the manifest and the
documents with their checksums, and nobody has signed it: that finds a file that was damaged or forgotten, and not
one that was changed on purpose. Whether a package was made as the formats promise is looked up inside the
package, where `contents` knows its kind.

This module is published with the data, for anyone to check a release with. It imports nothing of the
pipeline but its neighbours; it makes no package and signs nothing.
"""

from __future__ import annotations

import contextlib
import gzip
import hashlib
import http.client
import io
import json
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zlib
from pathlib import Path
from typing import Iterator

from . import contents, contract, documents, signature

MANIFEST = "manifest.json"
PACKED = "manifest.json.gz"
CHECKSUM = "manifest.sha256"
SIGNATURE = "manifest.json.sig"
INFO = "release-info.json"
HEAD = "data-"
# Says what is asking and nothing of who.
USER_AGENT = "bg-geospatial-data-scripts/1"
# No file of a head release is anywhere near this size; an address that sends more is not sending one.
MOST_HEAD_BYTES = 64 << 20
_BLOCK = 1 << 20


class Unreadable(RuntimeError):
    pass


class Unreachable(RuntimeError):
    """An address did not answer, or answered with something other than a file or the lack of one."""


def digest(path: Path) -> tuple[int, str]:
    """A file's size and SHA-256."""
    sha256 = hashlib.sha256()
    with Path(path).open("rb") as file:
        for block in iter(lambda: file.read(_BLOCK), b""):
            sha256.update(block)
    return Path(path).stat().st_size, sha256.hexdigest()


def unpacked_digest(path: Path) -> tuple[int, str]:
    """The size and SHA-256 of what a gzip file holds, without writing it anywhere."""
    sha256, size = hashlib.sha256(), 0
    try:
        with gzip.open(path, "rb") as file:
            for block in iter(lambda: file.read(_BLOCK), b""):
                size += len(block)
                sha256.update(block)
    except (OSError, EOFError, zlib.error) as error:
        raise Unreadable(f"{Path(path).name} cannot be unpacked") from error
    return size, sha256.hexdigest()


def head_tag(version: str) -> str:
    return f"{HEAD}{version}"


def pack(data: bytes) -> bytes:
    """The bytes as a gzip file, with neither a name nor a time in it: the same bytes make the same file."""
    packed = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=packed, mode="wb", compresslevel=9, mtime=0) as wrapper:
        wrapper.write(data)
    return packed.getvalue()


def _holds(packed: bytes, data: bytes) -> bool:
    """Whether a gzip file holds exactly these bytes. No more of it is unpacked than it takes to tell."""
    unpacker = zlib.decompressobj(wbits=31)
    try:
        return unpacker.decompress(packed, len(data) + 1) == data and unpacker.eof and not unpacker.unused_data
    except zlib.error:
        return False


def checksum_file(sha256: str) -> bytes:
    """The content of `manifest.sha256`: one line, as `sha256sum` writes it and checks it."""
    return f"{sha256}  {MANIFEST}\n".encode()


class Folder:
    """Releases kept in a folder."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root)

    def folder(self, tag: str) -> Path:
        return self.root / "download" / tag

    def asset(self, tag: str, file: str) -> Path:
        return self.folder(tag) / file

    def latest(self) -> str | None:
        pointer = self.root / "latest"
        return pointer.read_text(encoding="utf-8").strip() if pointer.is_file() else None

    def head(self, tag: str, name: str) -> bytes | None:
        """A file of a head release, or nothing when it is not there."""
        place = self.asset(tag, name)
        return place.read_bytes() if place.is_file() else None

    @contextlib.contextmanager
    def package(self, tag: str, file: str, most: int) -> Iterator[Path | None]:
        """Where a package's file can be read while the caller looks at it, or nothing when it is not there."""
        place = self.asset(tag, file)
        yield place if place.is_file() else None


def _opener() -> urllib.request.OpenerDirector:
    """Reads http and https, follows redirects between them, and refuses every other kind of address."""
    opener = urllib.request.OpenerDirector()
    for handler in (
        urllib.request.HTTPHandler, urllib.request.HTTPSHandler, urllib.request.HTTPRedirectHandler,
        urllib.request.HTTPDefaultErrorHandler, urllib.request.HTTPErrorProcessor, urllib.request.UnknownHandler,
    ):
        opener.add_handler(handler())
    return opener


class Address:
    """Releases at an address, read as an application reads them: without credentials, following redirects."""

    def __init__(self, base: str, user_agent: str = USER_AGENT, timeout: float = 60.0) -> None:
        if urllib.parse.urlsplit(base).scheme not in ("http", "https"):
            raise Unreachable(f"{base} is no http or https address")
        self.base = base.rstrip("/")
        self.user_agent = user_agent
        self.timeout = timeout
        self._opener = _opener()

    def _open(self, path: str) -> http.client.HTTPResponse | None:
        address = f"{self.base}/{path}"
        try:
            return self._opener.open(urllib.request.Request(address, headers={"User-Agent": self.user_agent}), timeout=self.timeout)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return None
            raise Unreachable(f"{address}: the server answered {error.code}") from error
        except (OSError, http.client.HTTPException) as error:
            raise Unreachable(f"{address}: {error}") from error

    def _read(self, path: str, most: int, target=None) -> bytes | None:
        """Reads what is at a path, into memory or into a file, and never more than one byte past `most`."""
        response = self._open(path)
        if response is None:
            return None
        taken, left = [], most + 1
        try:
            with response:
                announced = response.length  # nothing, when the server did not say how much it sends
                while left > 0:
                    block = response.read(min(_BLOCK, left))
                    if not block:
                        break
                    left -= len(block)
                    (taken.append if target is None else target.write)(block)
        except (OSError, http.client.HTTPException) as error:
            raise Unreachable(f"{self.base}/{path}: {error}") from error
        received = most + 1 - left
        if left > 0 and announced is not None and received < announced:
            # Told apart from a file that is wrong: this one never arrived.
            raise Unreachable(f"{self.base}/{path}: the connection ended after {received} of {announced} bytes")
        return b"".join(taken)

    def head(self, tag: str, name: str) -> bytes | None:
        data = self._read(f"download/{urllib.parse.quote(tag)}/{urllib.parse.quote(name)}", MOST_HEAD_BYTES)
        if data is not None and len(data) > MOST_HEAD_BYTES:
            raise Unreachable(f"{self.base}: {tag}/{name} is larger than any file of a head release")
        return data

    def latest(self) -> str | None:
        data = self._read(f"latest/download/{INFO}", MOST_HEAD_BYTES)
        if data is None:
            return None
        try:
            version = json.loads(data)["datasetVersion"]
        except (ValueError, KeyError, TypeError) as error:
            raise Unreachable(f"{self.base}: the newest release's information does not say its version") from error
        if not isinstance(version, str) or not contract.is_version(version):
            raise Unreachable(f"{self.base}: the newest release's information does not say its version")
        return head_tag(version)

    @contextlib.contextmanager
    def package(self, tag: str, file: str, most: int) -> Iterator[Path | None]:
        """A package's file, fetched to where it can be read while the caller looks at it, and removed after.

        No more is fetched than the manifest says the file holds, and one byte, which is enough to tell a
        longer file from the one described.
        """
        with tempfile.TemporaryDirectory() as folder:
            place = Path(folder) / "package"
            with place.open("wb") as target:
                found = self._read(f"download/{urllib.parse.quote(tag)}/{urllib.parse.quote(file)}", most, target)
            yield None if found is None else place


def _described(name: str, content: bytes) -> dict:
    return {"file": name, "sizeBytes": len(content), "sha256": hashlib.sha256(content).hexdigest()}


def release_info(manifest: dict, data: bytes, packed: bytes, key: str, generator: dict, written: dict[str, bytes]) -> dict:
    """The document beside a manifest: what the release consists of, for whoever publishes or mirrors it."""
    releases: dict[str, list[int]] = {}
    for package in manifest["packages"]:
        entry = releases.setdefault(package["release"], [0, 0])
        entry[0] += 1
        entry[1] += package["sizeBytes"]
    return {
        "schemaVersion": contract.SCHEMA_VERSION,
        "datasetVersion": manifest["datasetVersion"],
        "generatedAt": manifest["generatedAt"],
        "distribution": manifest["distribution"],
        "generator": generator,
        "manifest": {**_described(MANIFEST, data), "packed": _described(PACKED, packed)},
        "signature": {"file": SIGNATURE, "algorithm": signature.ALGORITHM, "encoding": signature.ENCODING, "keyId": key},
        "documents": [_described(name, content) for name, content in written.items()],
        "releases": [{"tag": tag, "assets": assets, "sizeBytes": size} for tag, (assets, size) in sorted(releases.items())],
        "totals": {
            "packages": len(manifest["packages"]),
            "sizeBytes": sum(package["sizeBytes"] for package in manifest["packages"]),
            "uncompressedSizeBytes": sum(package["uncompressedSizeBytes"] for package in manifest["packages"]),
        },
    }


def head_files(manifest: dict, key: str, generator: dict) -> dict[str, bytes]:
    """Every file of a manifest's head release but the signature, which only the holder of the key can make.

    `key` is the id of the key the manifest will be signed with. A manifest that breaks the contract is refused, and
    so is one that is larger than its readers take.
    """
    contract.check_manifest(manifest)
    data = contract.serialise(manifest)
    packed = pack(data)
    sha256 = hashlib.sha256(data).hexdigest()
    written = documents.write(manifest)
    info = release_info(manifest, data, packed, key, generator, written)
    contract.check_release_info(info, manifest, data, sha256)
    return {MANIFEST: data, PACKED: packed, CHECKSUM: checksum_file(sha256), INFO: contract.serialise(info), **written}


@contextlib.contextmanager
def _unpacked(file: Path) -> Iterator[Path]:
    """What a gzip file holds, as a file, while the caller looks at it."""
    with tempfile.TemporaryDirectory() as folder:
        place = Path(folder) / "unpacked"
        with gzip.open(file, "rb") as source, place.open("wb") as target:
            for block in iter(lambda: source.read(_BLOCK), b""):
                target.write(block)
        yield place


def _package_problems(place, package: dict) -> list[str]:
    name = f"{package['release']}/{package['file']}"
    with place.package(package["release"], package["file"], package["sizeBytes"]) as file:
        if file is None:
            return [f"{name} is missing"]
        if digest(file) != (package["sizeBytes"], package["sha256"]):
            return [f"{name} is not the file the manifest describes"]
        if package["compression"] == "gzip":
            try:
                if unpacked_digest(file) != (package["uncompressedSizeBytes"], package["uncompressedSha256"]):
                    return [f"{name} does not unpack to the file the manifest describes"]
            except Unreadable as error:
                return [str(error)]
        if not contents.looked_into(package):
            return []
        # The file is known to be the one described, so it unpacks, and to no more than the manifest says.
        with contextlib.nullcontext(file) if package["compression"] == "none" else _unpacked(file) as kept:
            return [f"{name}: {problem}" for problem in contents.problems(kept, package)]


def verify(place, tag: str, public_pem: bytes, packages: bool = True) -> list[str]:
    """Reads a release as a stranger would and says everything that is wrong with it. Empty means sound.

    `place` is a `Folder` or an `Address`. Without `packages`, only the head release's own files are read.
    """
    head = {name: place.head(tag, name) for name in (MANIFEST, CHECKSUM, SIGNATURE, INFO)}
    missing = [name for name, content in head.items() if content is None]
    if missing:
        return [f"{tag} has no {name}" for name in missing]
    data = head[MANIFEST]
    sha256 = hashlib.sha256(data).hexdigest()
    problems = []
    if head[CHECKSUM] != checksum_file(sha256):
        problems.append(f"{CHECKSUM} is not the checksum of the manifest")
    try:
        signature.verify(data, head[SIGNATURE], public_pem)
        signed_with = signature.key_id(public_pem)
    except signature.SigningError as error:
        problems.append(f"{SIGNATURE}: {error}")
        signed_with = None
    try:
        manifest, info = json.loads(data), json.loads(head[INFO])
    except ValueError:
        return problems + ["the manifest or the release's information is not JSON"]
    found = contract.manifest_problems(manifest)
    if found:
        return problems + found
    found = contract.release_info_problems(info, manifest, data, sha256)
    problems += [f"{INFO}: {problem}" for problem in found]
    if tag != head_tag(manifest["datasetVersion"]):
        problems.append(f"the manifest is of version {manifest['datasetVersion']}, the release is {tag}")
    shaped = not contract.schema_problems(info, "release-info")
    if shaped and signed_with not in (None, info["signature"]["keyId"]):
        problems.append(f"{INFO}: the key named is not the key the manifest is signed with")
    # The rest is checked as files: against the sizes and checksums listed when the release was built. A release
    # need not have a packed manifest, and then lists none.
    packed = [info["manifest"]["packed"]] if shaped and "packed" in info["manifest"] else []
    for listed in [*packed, *info["documents"]] if shaped else []:
        content = place.head(tag, listed["file"])
        if content is None:
            problems.append(f"{tag} has no {listed['file']}")
        elif _described(listed["file"], content) != listed:
            problems.append(f"{listed['file']} is not the file the release's information describes")
        elif listed in packed and not _holds(content, data):
            problems.append(f"{PACKED} does not unpack to the manifest")
    for package in manifest["packages"] if packages else []:
        problems += _package_problems(place, package)
    return problems


def checksums(root: Path) -> list[str]:
    """A line for every file of every release in a folder, as `sha256sum` writes them and, from that folder, checks them."""
    files = sorted(path for path in (Path(root) / "download").glob("*/*") if path.is_file())
    return [
        f"{digest(path)[1]}  download/{path.parent.name}/{path.name}"
        for path in files if not path.name.startswith(".") and not path.parent.name.startswith(".")
    ]


def _left_of(settlement: dict, here: set[str]) -> dict:
    """An entry of the index of settlements with the packages that are here only, and what is told of each of them."""
    stays = [place for place, package in enumerate(settlement["packages"]) if package in here]
    told = [name for name in ("packages", "regions") if name in settlement]
    return {**settlement, **{name: [settlement[name][place] for place in stays] for name in told}}


def only(manifest: dict, packages: list[dict]) -> dict:
    """The manifest with these of its packages. Sources, layers and settlements that none of them refers to are left out."""
    here = {package["id"] for package in packages}
    sources = {source for package in packages for source in package["sourceIds"]}
    layers = {layer for package in packages for layer in package["layers"]}
    settlements = [_left_of(settlement, here) for settlement in manifest["settlements"]]
    return {
        **manifest,
        "sources": [source for source in manifest["sources"] if source["id"] in sources],
        "layers": [layer for layer in manifest["layers"] if layer["id"] in layers],
        "packages": packages,
        "settlements": [settlement for settlement in settlements if settlement["packages"]],
    }


def held(manifest: dict, folder: Folder) -> tuple[dict, list[str]]:
    """The manifest of the packages a folder holds, out of a manifest that lists more, and what stands in its way.

    For whoever keeps a part of a release, such as one region on a server of their own. A package is taken when
    its file is in the folder; the file must then be the one the manifest describes, and what the package needs
    must be there as well. Sources, layers and settlements that no package left refers to are left out. Nothing
    else changes, so a folder that holds everything gives the manifest back as it was.
    """
    problems = contract.manifest_problems(manifest)
    if problems:
        return manifest, problems
    kept = []
    for package in manifest["packages"]:
        place = folder.asset(package["release"], package["file"])
        if place.is_file():
            kept.append(package)
            if digest(place) != (package["sizeBytes"], package["sha256"]):
                problems.append(f"{package['release']}/{package['file']} is not the file the manifest describes")
    here = {package["id"] for package in kept}
    for package in kept:
        problems += [f"{package['id']} needs {needed}, which is not here" for needed in package["dependencies"] if needed not in here]
    if not kept:
        problems.append("none of the manifest's packages is here")
    return only(manifest, kept), problems
