"""What is inside a package of context data or of pictures: how to read it, and how a stranger checks it.

A manifest gives a file's size and checksum, and `published` compares them. That says the file is the one its
builder made; it does not say the builder made it well. Here the file is opened. The package's entry in the
manifest decides what the file must hold, never what the file says of itself: a file that leaves out a
statement does not escape the check of it.

Grids of values
---------------
A package of context data that comes as tiles is a grid of values: land cover, the clay in the soil. A tile
is a PNG picture of 256 by 256 pixels with a palette, and the number of a pixel's colour in the palette is the
value. So a map engine draws the tile as it is, and a reader has the values themselves: a tile consists of the
five parts IHDR, PLTE, tRNS, IDAT and IEND, once each, and its rows are not filtered, so that IDAT unpacked is
256 times a zero and 256 values. No PNG library is needed for it, and `values_of` is all there is to it.

Value 0 is nothing known, and it alone is transparent. Every other value has a colour that no other value has,
so that a reader which is handed the colours of a picture, and not their numbers, can still tell the values
apart. What a value means is in the metadata, in the entry `values` (`values.schema.json`); whose the data is,
what time it is of and what it must not be taken for is in the entry `about` (`about.schema.json`).

Shapes
------
A package of context data that comes as a GeoPackage holds shapes with their attributes, such as borders. It
has a table for each kind of shape, and no two kinds in one table. The table `package_info` says which package
this is, and has the entry `about` as above and the entry `shapes` (`shapes.schema.json`): what the tables
are, what their attributes say, and what each value of an attribute stands for that is the code of a class.

Pictures
--------
A package of imagery is there to be looked at. Its tiles are WebP pictures of 256 by 256 pixels, packed with a
loss, and nothing is to be read from a pixel. A tile of which a part is not known says beside its colours how
opaque each pixel is. The metadata have the entry `about` as above, and no `values`.

This module is published with the data, for anyone to check a release with. It imports nothing of the
pipeline but its neighbours.
"""

from __future__ import annotations

import json
import sqlite3
import struct
import zlib
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote

from . import contract

# The kinds of data that come as grids of values, and how a file says in its metadata that it holds one.
GRIDS = (("context", "mbtiles"),)
ENCODING = "values"
TILE_SIZE = 256
# The value of a place of which nothing is known.
NOTHING = 0
# The colour of the finding that there is nothing: no eye sees it, and it is not the colour of not knowing.
CLEAR = "#ffffff01"
# What a tile begins with, and the parts it consists of.
SIGNATURE = b"\x89PNG\r\n\x1a\n"
PARTS = (b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND")
# Width, height, eight bits a pixel, colours by their number in a palette, and no interlacing.
HEADER = struct.pack(">IIBBBBB", TILE_SIZE, TILE_SIZE, 8, 3, 0, 0, 0)
# The kinds of data that come as pictures. What a tile of one consists of: its colours, or before them that it has more
# than colours, and how opaque each pixel is. How the colours begin: with a mark, and the width and the height.
PICTURES = (("imagery", "mbtiles"),)
PICTURE_PARTS = ((b"VP8 ",), (b"VP8X", b"ALPH", b"VP8 "))
FRAME = struct.pack("<3sHH", b"\x9d\x01\x2a", TILE_SIZE, TILE_SIZE)
# The kinds of data that come as shapes. The number of the form of their packages changes when a reader of the
# form before it could misread one.
SHAPES = (("context", "gpkg"),)
SHAPES_FORMAT = 1
# What a GeoPackage calls the kinds of shapes, and the number by which a shape itself says which it is.
_KINDS = {"areas": ("MULTIPOLYGON", 6), "lines": ("MULTILINESTRING", 5)}
# What it calls the types of attributes.
_TYPES = {"text": "TEXT", "whole": "INTEGER", "real": "REAL"}


class WrongTile(ValueError):
    """A tile is not what a tile of its kind must be. What this says fits behind the tile's name."""


def _colour(text: str) -> bytes:
    """A colour as four bytes: red, green, blue and how opaque it is."""
    colour = bytes.fromhex(text[1:])
    return colour if len(colour) == 4 else colour + b"\xff"


def colours(values: dict) -> list[str]:
    """The colour of each value of a grid from 1 on, given what its values mean."""
    return [one["colour"] for one in values["classes"]] if values["kind"] == "classes" else values["colours"]


def palette(values: dict) -> bytes:
    """The palette every tile of a grid has: four bytes for each value from 0 on."""
    return bytes(4) + b"".join(_colour(colour) for colour in colours(values))


def expanded(values: dict) -> dict:
    """What the values of a grid mean, given the catalogue's entry. There a scale has a `ramp` in place of its colours:
    the colours of a few of its numbers, the first and the last among them. Between two of them the colours go over
    evenly from one to the other."""
    if "ramp" not in values:
        return values
    first, step = values["first"], values["step"]
    places = [(round((number - first) / step), _colour(colour)) for number, colour in values["ramp"]]
    shown = []
    for (begin, one), (end, other) in zip(places, places[1:]):
        for place in range(begin, end):
            share = (place - begin) / (end - begin)
            shown.append(bytes(round(a + (b - a) * share) for a, b in zip(one, other)))
    shown.append(places[-1][1])
    written = ["#" + (colour.hex() if colour[3] != 0xFF else colour[:3].hex()) for colour in shown]
    return {**{name: value for name, value in values.items() if name != "ramp"}, "colours": written}


def about_of(entry: dict, source: dict) -> dict:
    """What a package says of itself, given the catalogue's entry of its layer and of its source."""
    return {
        "layer": entry["layer"], "source": source["id"], "credit": source["attribution"], "licence": source["licence"],
        **{name: entry[name] for name in ("date", "resolution", "changes", "caution")},
    }


def values_of(tile: bytes) -> tuple[bytes, bytes]:
    """The 65,536 values of a tile, row by row from the north and each row from the west, and its palette."""
    if tile[:8] != SIGNATURE:
        raise WrongTile("is no PNG picture")
    parts, place = [], 8
    while place < len(tile):
        length = int.from_bytes(tile[place:place + 4], "big")
        kind, body, check = tile[place + 4:place + 8], tile[place + 8:place + 8 + length], tile[place + 8 + length:place + 12 + length]
        if check != struct.pack(">I", zlib.crc32(kind + body)):
            raise WrongTile("is damaged")
        parts.append((kind, body))
        place += 12 + length
    if tuple(kind for kind, _ in parts) != PARTS:
        raise WrongTile("does not consist of IHDR, PLTE, tRNS, IDAT and IEND")
    header, colouring, opacity, packed, _ = (body for _, body in parts)
    if header != HEADER:
        raise WrongTile(f"is not {TILE_SIZE} by {TILE_SIZE} pixels of eight bits with a palette, not interlaced")
    width, unpacker = TILE_SIZE + 1, zlib.decompressobj()
    try:
        # No more is unpacked than tells a tile from something longer.
        rows = unpacker.decompress(packed, width * TILE_SIZE + 1)
    except zlib.error as error:
        raise WrongTile("cannot be unpacked") from error
    if not unpacker.eof or len(rows) != width * TILE_SIZE or rows[::width].strip(b"\0"):
        raise WrongTile("has rows that are filtered, or not as many values as pixels")
    opacity = opacity.ljust(len(colouring) // 3, b"\xff")
    return (
        b"".join(rows[start + 1:start + width] for start in range(0, len(rows), width)),
        b"".join(colouring[3 * number:3 * number + 3] + opacity[number:number + 1] for number in range(len(colouring) // 3)),
    )


def check_picture(tile: bytes) -> None:
    """Stops at a tile that is no whole picture of a tile's size. The colours are not unpacked, which takes a library."""
    parts, place = [], 12
    while place < len(tile):
        length = int.from_bytes(tile[place + 4:place + 8], "little")
        parts.append((tile[place:place + 4], tile[place + 8:place + 8 + length]))
        place += 8 + length + length % 2  # a part of an odd length is followed by a byte that says nothing
    if (tile[:4], int.from_bytes(tile[4:8], "little"), tile[8:12], place) != (b"RIFF", len(tile) - 8, b"WEBP", len(tile)):
        raise WrongTile("is no whole WebP picture")
    if tuple(kind for kind, _ in parts) not in PICTURE_PARTS:
        raise WrongTile("does not consist of VP8, or of VP8X, ALPH and VP8")
    if parts[-1][1][3:10] != FRAME:
        raise WrongTile(f"is not {TILE_SIZE} by {TILE_SIZE} pixels")


def _twice(names: list[str]) -> list[str]:
    return sorted({name for name in names if names.count(name) > 1})


def _code_problems(table: dict) -> list[str]:
    """Where the codes of a table of classes, and those that its translation leaves out, cannot be meant."""
    codes = [one["code"] for one in table["classes"]]
    return [
        *(f"the source's code {code} stands for more than one class" for code in _twice(codes)),
        *(f"the translation leaves out the code {code}, and no class has it" for code in table["translation"].get("except", []) if code not in codes),
    ]


def values_problems(values: Any) -> list[str]:
    """Everything wrong with what a grid says its values mean."""
    problems = contract.schema_problems(values, "values")
    if problems:
        return problems
    shown = colours(values)
    problems += [f"the colour {colour} stands for more than one value" for colour in _twice(shown)]
    if values["kind"] == "classes":
        if [one["value"] for one in values["classes"]] != list(range(1, len(shown) + 1)):
            problems.append("the classes are not numbered from 1 on, one after the other")
        problems += _code_problems(values)
    return problems


def shapes_problems(shapes: Any) -> list[str]:
    """Everything wrong with what a package of shapes says its tables hold."""
    problems = contract.schema_problems(shapes, "shapes")
    if problems:
        return problems
    lists, used = shapes["classLists"], set()
    problems += [f"the table {name} is described more than once" for name in _twice([table["name"] for table in shapes["tables"]])]
    for table in shapes["tables"]:
        name, attributes = table["name"], {attribute["name"]: attribute for attribute in table["attributes"]}
        # To SQLite a name is the same in capitals.
        columns = ["fid", "geom", *(attribute["name"].lower() for attribute in table["attributes"])]
        problems += [f"{name}: more than one column would be called {column}" for column in _twice(columns)]
        for attribute in table["attributes"]:
            its = attribute.get("classList")
            if its is not None and its not in lists:
                problems.append(f"{name}: the classes of {attribute['name']} are in the list {its}, and there is none")
            used.add(its)
        if table["colouredBy"] is not None:
            coloured = lists.get(attributes.get(table["colouredBy"], {}).get("classList"), {"classes": [{}]})
            if any("colour" not in one for one in coloured["classes"]):
                problems.append(f"{name}: it is coloured by {table['colouredBy']}, and that does not give every shape a colour")
    for name, its in lists.items():
        problems += [f"{name}: {problem}" for problem in _code_problems(its)]
        if name not in used:
            problems.append(f"no attribute has its classes in the list {name}")
    return problems


def about_problems(about: Any, package: dict) -> list[str]:
    """Where what a package says of itself is out of shape, or is not what the manifest says of it."""
    problems = contract.schema_problems(about, "about")
    if problems:
        return problems
    for what, inside, outside in (
        ("layer", [about["layer"]], package["layers"]), ("source", [about["source"]], package["sourceIds"]),
        ("licence", [about["licence"]["name"]], package["licences"]), ("credit", [about["credit"]], package["attribution"]),
    ):
        if inside != outside:
            problems.append(f"the {what} is {inside[0]!r} inside and {', '.join(repr(one) for one in outside)} in the manifest")
    return problems


def _document(place: str, held: dict[str, str], name: str) -> tuple[Any, list[str]]:
    """A JSON document out of the metadata of a file, and what is wrong if there is none."""
    if name not in held:
        return None, [f"there is no {name} in {place}"]
    try:
        return json.loads(held[name]), []
    except ValueError:
        return None, [f"{name} is not JSON"]


def _of_itself(place: str, held: dict[str, str], package: dict) -> list[str]:
    """What is wrong with what a file says of itself."""
    about, unread = _document(place, held, "about")
    return unread or [f"about: {problem}" for problem in about_problems(about, package)]


def _meaning(place: str, held: dict[str, str], name: str, check: Callable[[Any], list[str]]) -> tuple[Any, list[str]]:
    """The document of this name, which says what the content of a file means, and what is wrong with it. Without that
    document the content cannot be checked."""
    meaning, unread = _document(place, held, name)
    return meaning, unread or [f"{name}: {problem}" for problem in check(meaning)]


def _described(metadata: dict[str, str], package: dict, expected: dict[str, str | None]) -> list[str]:
    """Where the metadata of a tile package are not what follows from its entry in the manifest. What is expected to be
    nothing must not be in them."""
    zoom = package["zoom"]
    wanted = {
        "name": package["id"], "bounds": ",".join(repr(float(edge)) for edge in package["bounds"]),
        "minzoom": str(zoom["min"]), "maxzoom": str(zoom["max"]), **expected,
    }
    return [
        f"the metadata say {name} is {metadata.get(name)!r}, and it is {value!r}" for name, value in wanted.items() if metadata.get(name) != value
    ]


def _laid_out(database: sqlite3.Connection, package: dict) -> list[str]:
    """Where the tiles of a package are not those its entry in the manifest counts and places."""
    problems = []
    count, lowest, deepest = database.execute("SELECT count(*), min(zoom_level), max(zoom_level) FROM tiles").fetchone()
    if (count, lowest, deepest) != (package["tileCount"], package["zoom"]["min"], package["zoom"]["max"]):
        problems.append(f"it holds {count} tiles of zooms {lowest} to {deepest}")
    cell = package["cell"]
    if cell is not None:
        # Rows are counted from the south, the cell's from the north.
        (outside,) = database.execute(
            "SELECT count(*) FROM tiles WHERE zoom_level < ?1 OR tile_column >> (zoom_level - ?1) <> ?2 OR tile_row >> (zoom_level - ?1) <> ?3",
            (cell["z"], cell["x"], (1 << cell["z"]) - 1 - cell["y"]),
        ).fetchone()
        if outside:
            problems.append(f"{outside} of its tiles lie outside its cell")
    return problems


def _tile_problems(database: sqlite3.Connection, check: Callable[[bytes], None]) -> list[str]:
    """What is wrong with the tiles of a package, given what stops at a wrong one."""
    wrong = []
    for zoom, column, row, data in database.execute("SELECT zoom_level, tile_column, tile_row, tile_data FROM tiles ORDER BY 1, 2, 3"):
        try:
            check(data if isinstance(data, bytes) else b"")
        except WrongTile as error:
            wrong.append(f"tile {zoom}/{column}/{(1 << zoom) - 1 - row} {error}")
    # One broken tile says what is wrong with a thousand.
    return wrong[:1] + ([f"so {len(wrong)} of its tiles are wrong"] if len(wrong) > 1 else [])


def _drawn_problems(database: sqlite3.Connection, package: dict, form: str, encoding: str | None) -> tuple[dict[str, str], list[str]]:
    """The metadata of a package of drawn tiles, and what is wrong with them or with where the tiles lie."""
    metadata = dict(database.execute("SELECT name, value FROM metadata").fetchall())
    expected = {"format": form, "encoding": encoding, "attribution": ", ".join(package["attribution"])}
    return metadata, _described(metadata, package, expected) + _of_itself("the metadata", metadata, package) + _laid_out(database, package)


def _grid_problems(database: sqlite3.Connection, package: dict) -> list[str]:
    metadata, problems = _drawn_problems(database, package, "png", ENCODING)
    values, unusable = _meaning("the metadata", metadata, "values", values_problems)
    if unusable:
        return problems + unusable  # what the tiles must look like is not known
    if values.get("statistic") != package.get("statistic"):
        problems.append(f"values: the statistic is {values.get('statistic')!r} inside and {package.get('statistic')!r} in the manifest")
    expected = palette(values)
    known = bytes(range(len(expected) // 4))

    def check(tile: bytes) -> None:
        found, coloured = values_of(tile)
        if coloured != expected:
            raise WrongTile("has other colours than the metadata give")
        if found.translate(None, known):
            raise WrongTile("has a value that stands for nothing")
        if not found.strip(b"\0"):
            raise WrongTile("knows nothing, and there should be no such tile")

    return problems + _tile_problems(database, check)


def _picture_problems(database: sqlite3.Connection, package: dict) -> list[str]:
    _, problems = _drawn_problems(database, package, "webp", None)
    return problems + _tile_problems(database, check_picture)


def _shape(content: Any) -> tuple[int, int] | None:
    """The number of a shape's coordinate system in the file and the number of its kind, as the shape itself says them.
    Nothing, where there is no shape, or one without a part."""
    try:
        if content[:3] != b"GP\0":
            return None
        begin = 8 + (0, 32, 48, 48, 64)[content[3] >> 1 & 7]  # behind the shape's extent, of which there are these forms
        (system,) = struct.unpack_from("<i" if content[3] & 1 else ">i", content, 4)
        kind, parts = struct.unpack_from("<II" if content[begin] else ">II", content, begin + 1)
    except (TypeError, IndexError, struct.error):
        return None
    return (system, kind) if parts else None


def _table_problems(database: sqlite3.Connection, table: dict, lists: dict, crs: str) -> tuple[int, list[str]]:
    """How many shapes a table holds, and where it is not as it is described."""
    name, (kind, number) = table["name"], _KINDS[table["shapes"]]
    described = database.execute(
        "SELECT g.geometry_type_name, g.z, g.m, s.organization || ':' || s.organization_coordsys_id, g.srs_id FROM gpkg_geometry_columns AS g "
        "JOIN gpkg_spatial_ref_sys AS s ON s.srs_id = g.srs_id WHERE g.table_name = ? AND g.column_name = 'geom'",
        (name,),
    ).fetchone()
    columns = [(column, values) for _, column, values, *_ in database.execute(f'PRAGMA table_info("{name}")')]
    wanted = [("fid", "INTEGER"), ("geom", kind), *((attribute["name"], _TYPES[attribute["type"]]) for attribute in table["attributes"])]
    if described is None or described[:4] != (kind, 0, 0, crs) or columns != wanted:
        return 0, [f"it is no table of shapes in {crs} with the columns {', '.join(f'{column} {values}' for column, values in wanted)}"]
    problems = []
    (count,) = database.execute(f'SELECT count(*) FROM "{name}"').fetchone()  # noqa: S608
    (indexed,) = database.execute(
        "SELECT count(*) FROM gpkg_extensions WHERE table_name = ? AND column_name = 'geom' AND extension_name = 'gpkg_rtree_index'", (name,),
    ).fetchone()
    # The plain table in which SQLite keeps the numbers of the shapes that are in the index.
    if not indexed or database.execute(f'SELECT count(*) FROM "rtree_{name}_geom_rowid"').fetchone() != (count,):  # noqa: S608
        problems.append("its spatial index does not have every shape")
    wrong = [
        fid for fid, content in database.execute(f'SELECT fid, geom FROM "{name}" ORDER BY fid')  # noqa: S608
        if _shape(content) != (described[4], number)
    ]
    if wrong:
        problems.append(f"{len(wrong)} of its records, number {wrong[0]} for one, have no shape of the kind and in the coordinate system that they should")
    for column, its in ((attribute["name"], attribute["classList"]) for attribute in table["attributes"] if "classList" in attribute):
        known = {one["code"] for one in lists[its]["classes"]}
        values = [value for (value,) in database.execute(f'SELECT DISTINCT "{column}" FROM "{name}" ORDER BY 1')]  # noqa: S608
        problems += [f"{column} is {value!r} somewhere, and that stands for nothing" for value in values if value is not None and str(value) not in known]
        if None in values and column == table["colouredBy"]:
            problems.append(f"some of its shapes have no {column}, and so no colour")
    return count, problems


def _shape_problems(database: sqlite3.Connection, package: dict) -> list[str]:
    info = dict(database.execute("SELECT key, value FROM package_info").fetchall())
    cell = package["cell"]
    wanted = {
        "format": str(SHAPES_FORMAT), "id": package["id"], "layer": package["layers"][0], "crs": package["crs"], "records": str(package["featureCount"]),
        "cell": None if cell is None else f"{cell['z']}/{cell['x']}/{cell['y']}",
    }
    problems = [f"package_info says {name} is {info.get(name)!r}, and it is {value!r}" for name, value in wanted.items() if info.get(name) != value]
    problems += _of_itself("package_info", info, package)
    shapes, unusable = _meaning("package_info", info, "shapes", shapes_problems)
    if unusable:
        return problems + unusable  # what the tables must look like is not known
    held = sorted(name for (name,) in database.execute("SELECT table_name FROM gpkg_contents WHERE data_type = 'features'"))
    described = sorted(table["name"] for table in shapes["tables"])
    if held != described:
        return [*problems, f"its tables of shapes are {', '.join(held)}, and it describes {', '.join(described)}"]
    count = 0
    for table in shapes["tables"]:
        its, wrong = _table_problems(database, table, shapes["classLists"], package["crs"])
        count += its
        problems += [f"{table['name']}: {problem}" for problem in wrong]
    return problems + ([f"it holds {count} shapes"] if count != package["featureCount"] else [])


# What a file must hold, by the kind of data and the format its entry in the manifest names.
_CHECKS = {**dict.fromkeys(GRIDS, _grid_problems), **dict.fromkeys(PICTURES, _picture_problems), **dict.fromkeys(SHAPES, _shape_problems)}


def looked_into(package: dict) -> bool:
    """Whether anything is known here of what the file of such a package must hold."""
    return (package["type"], package["format"]) in _CHECKS


def problems(path: Path, package: dict) -> list[str]:
    """Everything wrong with what a package's file holds, given its entry in the manifest. The file is the one a
    reader keeps, unpacked. Of a kind of data that is not looked into, nothing is said."""
    if not looked_into(package):
        return []
    database = sqlite3.connect(f"file:{quote(str(path))}?mode=ro&immutable=1", uri=True)
    try:
        return _CHECKS[package["type"], package["format"]](database, package)
    except sqlite3.DatabaseError as error:
        return [f"it cannot be read as {package['format']}: {error}"]
    finally:
        database.close()
