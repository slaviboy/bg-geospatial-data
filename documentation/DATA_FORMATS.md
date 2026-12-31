# The formats

What a release consists of, file by file. The shapes of the JSON documents are in `schema/`; this page says
what a schema does not: what is inside the packages, and what the documents mean for a reader.

## The files of a head release

A dataset version has a head release, tagged `data-<version>`, with eight files:

| File | What it is |
|---|---|
| `manifest.json` | everything a reader needs to know before it downloads anything (`schema/manifest.schema.json`) |
| `manifest.json.gz` | the same manifest as a gzip file, a fraction of the download |
| `manifest.sha256` | one line, `<sha-256>  manifest.json`, as `sha256sum` writes it and checks it |
| `manifest.json.sig` | the signature of the manifest's bytes: ECDSA over P-256 with SHA-256, in DER, as one line of Base64 |
| `release-info.json` | what the release consists of, for whoever publishes, mirrors or checks it (`schema/release-info.schema.json`) |
| `DATA_SOURCES.md` | every source in this release: publisher, licence, rights, how current, when retrieved |
| `DATA_LICENCES.md` | every licence in this release, the sources under it, the packages that carry it |
| `ATTRIBUTION.md` | the credits this release owes, layer by layer |

The three documents for people are written from the manifest and say nothing the manifest does not.

### How a JSON document is written

UTF-8, one property a line with one space of indentation, text as it is and not as escapes, a final line
break. The signature and the checksum are of these bytes, so a document is written once and never formatted
again: a reader checks the bytes it received, then parses them. Whoever takes the packed manifest unpacks it
first: the signature and the checksum are of what it unpacks to. Readers ignore properties they do not know;
`schemaVersion` changes only when a reader of the earlier form could misread the document.

A manifest has at most 16 MiB. All of it has to be in memory before the signature can be checked, so a reader
decides beforehand how much it takes of whatever is sent in its place, packed or unpacked.

### What checks what

- The signature is of the manifest. The public key is with the reader beforehand; `release-info.json` names
  the key by the SHA-256 of its DER form (`signature.keyId`), so that a reader with several keys knows which
  to use, and no reader takes a key from a release.
- The manifest names every package with its size and its SHA-256, as downloaded and as unpacked.
- `release-info.json` names the manifest, the packed manifest and the three documents with their sizes and
  SHA-256, and every release that the manifest's packages are in, with the number of its assets and their size
  together. It is not signed ([RELEASES.md](RELEASES.md#checking-a-release)).

## The manifest

| Property | Meaning |
|---|---|
| `schemaVersion` | `1` |
| `datasetVersion` | year, month and a number: `2027.01.1`. A later release has a later version |
| `generatedAt` | when the manifest was made, in UTC |
| `country` | `BG` |
| `distribution` | `public` for what is published. The other value, `local`, is that of a release that is not |
| `grid` | how cells are numbered: the tile pyramid of web maps |
| `coordinateSystems` | every coordinate system the release uses, and for what |
| `sources` | every source of the release with its own terms: licence, redistribution, commercial use, share-alike, credit (`attribution`), up to when its data is current (`updatedAt`), when it was retrieved (`retrievedAt`). A credit that is too long for the corner of a map has the words of it that stand there as well (`shortAttribution`) |
| `layers` | the layers a user can choose between, in the order they are offered, with titles in Bulgarian and English |
| `withdrawn` | layers that earlier releases had and that are given out no longer: which, since when, and why ([RELEASES.md](RELEASES.md#what-is-withdrawn)). Not there where nothing was withdrawn |
| `packages` | every package: see `schema/package.schema.json` and [OFFLINE_PACKAGES.md](OFFLINE_PACKAGES.md) |
| `settlements` | an index by the codes of settlements, for data that goes by them: for each code the settlement's name, municipality and district, the real extent of its records and the packages that hold them, and in `regions` which of its numbered regions each of these packages has. Empty in a release that has no such data |

A package's entry gives its `id`, `type`, `layers`, the `version` in which its file last changed, `format`
and `compression`, the `release` and `file` it is downloaded as, its size and SHA-256 as downloaded and as
unpacked, its `bounds` and `cell`, the ids of its sources with their `licences` and `attribution`, the
packages it needs (`dependencies`), and up to when its sources say its content is current
(`sourceUpdatedAt`). A vector package also gives its coordinate system and the number of its records, a tile
package its range of zooms and the number of its tiles.

Where a source says how uncertain its numbers are, its layer comes in three packages for every place: one with
its estimate and two with the ends of the range in which it expects the true value. `statistic` says which of
them a package is: `mean`, `p05` or `p95`. A map draws the estimate. Two packages that hold the same tiles of
the same layer always differ in it, so a reader never has to choose between two files that seem to be the same.

## Cadastre packages

A GeoPackage, compressed with gzip for the download; the reader unpacks it and keeps the GeoPackage. One
file holds one layer of one cell.

| Table | Content |
|---|---|
| `parcels`, `buildings` or `units` | the layer. `fid` is the record's number in this file; `geom` is its shape, a multipolygon in EPSG:7801 with the corners exactly as the source published them, in their order. A record whose source has no shape has none here |
| `issues` | what the validation of the import recorded about a record of this file: `feature` (the record's `fid`), `code`, `detail` (JSON) |
| `settlements` | the settlements whose records are in the file: `ekatte`, `name`, `municipality`, `district` |
| `package_info` | `key` and `value`: `format` (`1`), `id`, `layer`, `cell` (`z/x/y`), `crs`, `records` |

The layer has every attribute the source gives it, under the source's own name, as a fixed list of columns
that is the same in every file. `AREA`, `PERIM` and `apparea` are real numbers; `appcount`, `cadapp`,
`cadbuild`, `cadimm`, `cadreg` and `flrcount` are whole numbers; everything else is text. `cadnum` is the
cadastral identifier.

- parcels: `AREA`, `cadimm`, `cadnum`, `cadreg`, `cattype`, `ekatte`, `ekattefn`, `immaddr`, `oldident`,
  `parcel`, `PERIM`, `place`, `propcode`, `proptype`, `purpcode`, `purptype`, `quarname`, `quarter`,
  `regname`, `strename`, `strnum`, `usecode`, `usetype`, `validate`
- buildings: `appcount`, `AREA`, `cadbuild`, `cadimm`, `cadnum`, `cadreg`, `ekatte`, `ekattefn`, `flrcount`,
  `funccode`, `functype`, `immaddr`, `oldident`, `PERIM`, `propcode`, `proptype`, `quarname`, `regname`,
  `strename`, `strnum`, `validate`
- units: `addrflr`, `adjpart`, `apparea`, `appcode`, `appnum`, `apptype`, `AREA`, `blocknum`, `cadapp`,
  `cadbuild`, `cadimm`, `cadnum`, `cadreg`, `ekatte`, `ekattefn`, `entrance`, `flrcount`, `flrnum`,
  `immaddr`, `PERIM`, `propcode`, `proptype`, `quarname`, `regname`, `strename`, `strnum`, `validate`

The layer has a spatial index (the GeoPackage R-tree) and an index on `cadnum`.

Nothing is repaired: a shape is what the source published. What is wrong or merely notable about a record
is a row in `issues`, never a change to the record. Nothing of who owns what is in any package: the source's
registers of ownership are not part of this data.

**What could name a person is left out.** Some columns hold what somebody typed when the register was made, and now
and then that is the name of an owner. So a text is here if each of its words stands in a list of words that are
nobody's name, and if it has no number of ten digits, also none with a gap after the sixth. Letters that stand one by
one are taken for a word. Otherwise the column is empty, and `issues` has a row with the code `attribute.withheld`
that names the column. That holds for every column of text but `cadnum`. So a text can be missing that names nobody,
for a rare word or a slip. Remarks that something was paid or not are left out as well.

The names of places are too many to be read: `ekattefn`, `regname`, `quarname`, `strename` and `place`. One that has a
word in it that is in no list is here if at least five records of the settlement have it, those of all three layers
together. Streets and quarters are here in any case if they say that they are one ("ул.", "бул.", "кв."), whoever they
are called after. A name in `place`, which says what the land is called, is left out if it has the form of a person's.
A street or a quarter that does not say what it is, and has that form or two such words side by side, could be a
person's too, and so could a given name beside such a word in `place`. They are here if fifty records of the settlement
have them. A street is here with fewer as well if the settlement or fifteen others have it with "ул.".

`immaddr`, the address, is put together out of other columns. Where something in it was left out there, or stands
nowhere else and has such a word, the address goes without that part, and `issues` names it as well.

The same records give the same file, byte for byte: nothing in it depends on when it was built. That holds for the
records of its settlements in other files as well, for a name of a place counts by them.

## Tile packages

An MBTiles file (version 1.3), not compressed for the download: the tiles inside are compressed already.

| Part | Content |
|---|---|
| `metadata` | `name` (the package's id), `bounds`, `minzoom`, `maxzoom`, and from the tiles' builder `format`, `type`, `version`, `compression`, `encoding`, `attribution`, `json`, `about`, `values`, where it gives them |
| `tiles` | `zoom_level`, `tile_column`, `tile_row`, `tile_data`, with a unique index on the first three. Rows are counted from the south, as MBTiles counts them (TMS): row `y` of the grid is row `2^zoom - 1 - y` here |

The file's `application_id` is `0x4D504258`, by which an MBTiles file says what it is. Its pages are 1 KB,
which wastes least for tiles of a few kilobytes each.

### Base map

Vector tiles in the OpenMapTiles schema, each a gzip-compressed Mapbox Vector Tile, zooms 0 to 14. The
`json` entry of the metadata lists the layers of the tiles and their fields. [Planetiler](https://github.com/onthegomap/planetiler)
makes them out of an extract of OpenStreetMap, of coastlines and centre lines of lakes that were worked out from
OpenStreetMap, and, for the lowest zooms, of Natural Earth.

### Terrain

Raster tiles of 256 pixels, PNG, zooms 9 to 12, with `encoding` = `terrarium` in the metadata. A pixel's
height in metres is

    red * 256 + green + blue / 256 - 32768

The heights are those of the Copernicus GLO-30 surface model: the surface that a radar sees, with buildings
and tree cover on it, not the bare ground, above the EGM2008 geoid. At zoom 12 a pixel is drawn from the
model's posts by bilinear interpolation; below that it is the average of the posts it covers. Open sea is
height 0. A height is never made up: where the model has no value, no package is built.

### Grids of values

Data that has a value for every place, such as what covers the land or how much clay is in the soil, comes as
raster tiles of 256 pixels, PNG, with `encoding` = `values` in the metadata. The tiles are pictures with a
palette, and **the number of a pixel's colour in the palette is the value**. So a map engine draws a tile as
it is, and a program that wants to know what is at a place reads one number. The metadata's entry `values`
says what each number means.

The values of a tile can be read without a library for pictures. A tile consists of the PNG signature and
exactly five parts, in this order: `IHDR` (256 by 256 pixels, 8 bits, palette, not interlaced), `PLTE`,
`tRNS`, `IDAT`, `IEND`. No row is filtered. So the content of `IDAT`, unpacked with zlib, is 256 rows of 257
bytes, each a zero and then the 256 values from west to east, the northernmost row first; the value of the
pixel in column `x` of row `y` is byte `257 * y + x + 1`. A program that is handed the colours of a picture,
and not their numbers, can tell the values apart as well: no two values of a grid have the same colour, not
even where the colours have been multiplied by their opacity.

**Value 0 is "nothing known"**, and it is transparent. The source has nothing there, or says itself that it does
not know. A place without a tile says the same. That something is known to be absent is a value of its own:
"no loss of tree cover seen" and "never water" are findings. Such a value may have the colour `#ffffff01`, a
white that no eye sees; every other value has an opaque colour.

`values` is a JSON document (`schema/values.schema.json`) of one of two kinds.

- `"kind": "classes"`: `classes` lists them, from value 1 on, each with `value`, the `code` the source has for
  it, its `name` in Bulgarian and in English, and its `colour`. `translation` says whose the Bulgarian names
  are: `official` is true where a public authority published them, and `by` says which and where; it is false
  where they were translated for these packages. `except` lists the codes of classes that the authority does
  not name; their names were translated for these packages.
- `"kind": "numbers"`: value `v` stands for the number `first + (v - 1) * step`. `quantity` says of what, in
  both languages, `unit` in which unit (`null` where a number has none), and `colours` lists the colour of
  each value from 1 on; there are as many values as colours. Where a source says how uncertain it is,
  `statistic` says which of its figures these are: its estimate (`mean`), or the lower (`p05`) or upper (`p95`)
  end of the range in which it expects the true value in nine cases of ten.

How a tile was made from the source:

- The deepest zoom is one at which no pixel of the source is lost: from the middle of one pixel of a tile to
  the middle of the next is nowhere further than one pixel of the source. A pixel of the deepest zoom has
  the value that the source has at the pixel's middle. Nothing is blended and nothing is worked out between
  two pixels of the source, so the edges of the source's own pixels can be seen when a map is enlarged.
- A number is brought to the nearest step of the scale, halfway between two to the higher one. So it differs
  from the source's by half a step at most. No number is moved to the end of a scale: the scale reaches as
  far as the source's numbers do.
- A pixel of a smaller zoom is worked out from all the pixels of the deepest zoom that lie under it, and not
  from the zoom below it. `smallerZooms` says how: for classes `most-frequent`, the class that most of them
  have, and of two that are equally frequent the one that comes first in the table; for numbers `mean`, the
  mean of the source's numbers. Either is said only where at least half of the pixels under it are known;
  otherwise it is 0. Whoever wants to know what the source says of a place reads the deepest zoom.

### Pictures

A picture of the ground, taken from a satellite, comes as raster tiles of 256 pixels, WebP, with `format` = `webp`
in the metadata. They have no `encoding`: a picture is there to be looked at. It is packed with a small loss, so
the colour of a pixel is near to what the source has there and not the same, and nothing is to be read from it.

A tile consists of the part `VP8 `, or, where something in it is not known, of `VP8X`, `ALPH` and `VP8 `: then
the pixels of which nothing is known are transparent and all others opaque. Where nothing is known at all there is no
tile.

How a tile was made from the source:

- The source says what share of the light that falls on the ground the ground throws back, in red, in green and in
  blue. A quarter of the light or more is shown as white, and what is less by the curve of sRGB. That is the same
  in every tile of the country. Nothing is stretched to make a place look its best, so the packages of neighbouring
  cells fit together.
- The deepest zoom is the one whose pixels are nearest in size to the source's; they may be up to 1.4 times as far
  apart. A pixel is worked out between the four of the source around its middle.
- A pixel of a smaller zoom has the mean of the light of all the pixels of the deepest zoom that lie under it, and
  the curve comes after that. It is transparent where less than half of them are known.

## Packages of shapes

Context data that its source has as shapes with attributes, such as borders, comes as a GeoPackage, compressed
with gzip for the download; the reader unpacks it and keeps the GeoPackage. It speaks in the source's own terms:
its shapes, its attributes under its own names, its coordinate system.

| Table | Content |
|---|---|
| one for each kind of shape in the layer, such as areas and lines | `fid` numbers the records. `geom` is the shape, a multipolygon or a multilinestring in the coordinate system that the manifest gives (`crs`), with the corners exactly as the source has them, in their order. The other columns are attributes of the source. Every table has a spatial index (the GeoPackage R-tree) |
| `package_info` | `key` and `value`: `format` (`1`), `id`, `layer`, `cell` (`z/x/y`, and no such entry in a package of the whole country), `crs`, `records` for all tables together, and the JSON documents `about` and `shapes` |

The entry `shapes` (`schema/shapes.schema.json`) says how the tables are to be read:

- `tables` lists every table of shapes, in the order in which they are drawn, the first under the others: its
  `name`, its `title` in Bulgarian and in English, and whether its `shapes` are `areas` or `lines`.
- `attributes` of a table are those that were taken along, in the order of the columns, each with the name that
  the source gives it, a `title` in both languages and its `type`: `text`, `whole` or `real`. A number has a
  `unit` where it has one. A record without a value is one of which the source says nothing.
- `nothing` is the number that a source writes where it does not know. It is left in the column as it is.
- An attribute with a `classList` holds codes. The list, one of `classLists`, has for each `code` its `name` in
  Bulgarian and in English, and says in `translation` whose the Bulgarian names are, as a grid of values does.
  Several attributes can have their codes from one list. No code occurs that its list does not have.
- `colouredBy` names the attribute whose class gives each shape a colour. It is `null` for shapes that neither
  their source nor these packages give colours to.

Nothing is repaired: a shape that its source has twice is here twice, and one whose outline crosses itself still
does. The same records give the same file, byte for byte.

## What a package of context data says of itself

A package of context data, and one of pictures, holds one layer made from one source, because the sources come
under different terms. The file itself says whose the data is, so that a copy that is passed on without its
manifest still does: the entry `about`, in the `metadata` of a tile package and in the `package_info` of a
package of shapes, is a JSON document (`schema/about.schema.json`).

| Property | Meaning |
|---|---|
| `layer`, `source` | the ids of the layer and of the source, as in the manifest |
| `credit` | the credit that is owed wherever the content is shown or passed on, word for word |
| `licence` | `name` and `url` |
| `date` | the time the content is of, not when it was published or fetched: a year or a day, or two with a slash between them for all the time from the first to the last |
| `resolution` | how fine the source is: `metres`, the side of its pixel on the ground or the narrowest shape that a drawn map shows, and for a drawn map `scale`, what its scale is one to |
| `changes` | what was changed between the source and this file, in Bulgarian and in English |
| `caution` | what the content is, and what it must not be taken for, in Bulgarian and in English |

`scripts/verify-packages.py` compares these statements with the manifest, and reads every tile of a grid of
values: that it is made as described here, that it has the colours the metadata give, and that each of its
values stands for something. Of a package of shapes it reads every record: that the tables and columns are those
that are described, that each shape is of the right kind, in the right coordinate system and in the index, and
that every code has a class. Of a package of pictures it reads that every tile is a whole WebP file of 256 by 256
pixels; it does not unpack the colours.
