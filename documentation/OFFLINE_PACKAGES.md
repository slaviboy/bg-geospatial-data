# Packages

How the data is cut into files, how a reader chooses the files for an area, and how it knows the size of a
download before it starts. `catalog/datasets.json` and `catalog/regions.json` say the same to a program.

## Cells

Packages are cut on the tile pyramid of web maps ([COORDINATES.md](COORDINATES.md)). A package belongs to one
cell, named in its id, or to no cell when it covers the whole country.

A package's `bounds` in the manifest are the extent of what is in the file: of tiles that are cut into cells, the
edges of the cell, and of shapes their own. A shape that crosses the edge of a cell is in one file only, and that
file's bounds reach across the edge, so a rectangle on the other side still finds it. Always choose by `bounds`; use
`cell` only to tell which packages belong together.

## The datasets

### Cadastre: `cadastre-<layer>-z<z>-<x>-<y>`

One file for each layer (parcels, buildings, units) of each cell that has records of it, so that each layer
can be chosen and sized on its own.

- Every record is in exactly one file. A parcel goes to the cell that holds the middle of the rectangle
  around it. A building goes where its parcel goes, and a unit where the parcel of its building goes, so
  everything that stands on a parcel is in the cell of that parcel, however the shapes lie. A building or
  unit whose parcel is not in the data goes by its own place, and a record with no shape goes where most of
  its settlement is.
- Cells start at zoom 10. A cell with more than 50,000 records of all three layers together is divided into
  its four children, and so on down to zoom 14 at most. Where there is little, files are few; where there is
  much, they stay small.
- The buildings of a cell need its parcels, and its units need its buildings: `dependencies` says so.

### Base map: `basemap-overview`, `basemap-z9-<x>-<y>-low`, `basemap-z9-<x>-<y>-high`

- `basemap-overview` holds zooms 0 to 8 of the whole country, in one file.
- Each cell of zoom 9 that has tiles has a `low` package, which needs the overview, with zooms 9 to 12 or as deep
  as there are tiles, and, where there are tiles that deep, a `high` package with zooms 13 and 14, which needs
  `low`.

### Terrain: `terrain-z9-<x>-<y>`

One file for each cell of zoom 9, with zooms 9 to 12. It needs nothing. Its layer is called `elevation`.

### Context data: `context-<layer>-z9-<x>-<y>` or `context-<layer>`

What other sources know of the land. Every layer is a dataset of its own, made from one source, and a package
holds one layer: so the terms of one source never come to lie on the data of another. None of these packages
needs another one.

| Layer | What it says of a place | Packages | Zooms |
|---|---|---|---|
| `land-cover` | what covers the ground, by satellite, 2021 | a file for each cell of zoom 9 | 9 to 15 |
| `surface-water` | how often it is under water, 1984 to 2024 | a file for each cell of zoom 9 | 9 to 13 |
| `tree-cover-loss` | in which year its trees were lost, 2001 to 2025 | a file for each cell of zoom 9 | 9 to 13 |
| `soil-ph`, `soil-clay`, `soil-carbon`, `soil-stones` | what a model expects of the soil 5 to 15 centimetres down | three files for each layer | 5 to 9 |
| `earthquake-hazard` | how strongly the ground may shake | one file | 5 to 8 |
| `borders` | in which district it lies, and where the borders run on a map of 1:1,000,000 | one file | none: shapes |

- The borders are shapes with attributes ([DATA_FORMATS.md](DATA_FORMATS.md#packages-of-shapes)). A shape is never
  cut: it is whole in one file.
- A source that is small for the whole country is one file. A large one is cut into the cells of the terrain.
- The deepest zoom is as deep as the source is fine ([DATA_FORMATS.md](DATA_FORMATS.md#grids-of-values)); a
  map that is enlarged beyond it shows the same pixels larger. The model of earthquakes is so coarse that it
  is drawn deeper than that, so that the edges of its squares are where they belong.
- Of the soil the source says how uncertain it is, and that is in files of its own: `context-soil-clay` holds
  what is expected, `context-soil-clay-p05` and `context-soil-clay-p95` the two ends of the range in which the
  true value is expected in nine cases of ten. The range is wide. Whoever shows the first file should show it.
- What a layer is, what time it is of and what it must not be taken for is inside each file. None of it is a
  measurement of a parcel.

### Imagery: `imagery-satellite-z9-<x>-<y>-low`, `imagery-satellite-z9-<x>-<y>-high`

The ground as a satellite sees it, in pixels of 10 metres: for each place the middle value of all that Sentinel-2
measured there in 2021. It is no photograph of one day and no orthophoto. A parcel is a few pixels of it, so it
serves to find one's way, and nothing can be measured on it.

- Each cell of zoom 9 has a `low` package with zooms 9 to 12, which needs nothing, and a `high` package with zooms
  13 and 14, which needs `low`.
- Like context data, imagery comes one layer and one source to a package, and each file says inside whose it is
  ([DATA_FORMATS.md](DATA_FORMATS.md#pictures)).

## Choosing the packages for an area, and their size

The estimate is exact because it adds up sizes the manifest states; nothing is guessed from the area of the
rectangle. For a rectangle (west, south, east, north), the layers asked for and, for tiles, the deepest zoom
wanted:

1. A package is **touched** when its `bounds` and the rectangle have at least a point in common. Edges count.
2. Packages of one type that have the same `cell` belong together, and so do those of one type that have none. When
   one of them is touched, all of them are. This is what brings in what belongs to a shape and lies in another file of
   the same cell, with other bounds.
3. Of these, take every package of the layers asked for. Of tile packages, take those whose lowest zoom is not
   deeper than the deepest zoom wanted.
4. Add what those packages need, and what the added ones need, until nothing is added.
5. Leave out every package that is installed in the version the manifest gives it, and every one whose content is
   there already, whatever version it came with: that is what `uncompressedSha256` tells. The sum of `sizeBytes`
   of the rest is the download; the sum of `uncompressedSizeBytes` is the space it takes.

A small rectangle never pulls in the country: it takes the files of the cells it touches and what they
need. It can take two cells where one would seem enough, when it lies on an edge. That is a file too many at
times, and never one too few.

## Versions, files and addresses

A package that did not change from one release to the next keeps its `version`, its `file` and its
`release`: nothing is uploaded again and nothing is downloaded again. A reader compares, for each package it
has, the version it installed with the version in the newest manifest, and fetches what differs.

A package that is new or different gets the version of the dataset and goes into a release named after the
package alone:

- `<type>-<version>` for a package of the whole country or of a cell coarser than zoom 10;
- `<type>-z8-<x>-<y>-<version>` for one of a cell of zoom 10 or finer, where the cell in the name is the one of
  zoom 8 that it lies in.

So the address of a package, `download/<release>/<file>`, never changes once it is published, and adding or
changing one package moves no other.

## Limits

| Limit | Value | Why |
|---|---|---|
| Size of one file | 1 GiB | half of what a release asset may be, so that a failed download is not a day's work lost |
| Files in one release | 900 | a release takes 1,000 assets; the rest is room |

A manifest that breaks either is refused where it is built and by `scripts/verify-packages.py`.

## Installing a package

Download to a temporary name, resuming with a range request after an interruption. Compare the size and the
SHA-256 with the manifest. Unpack if `compression` is `gzip`, and compare the size and SHA-256 again with
the unpacked values. Only then move the file to where it is read from, and record it as installed in the
version the manifest gave. A file that fails any step is deleted, never kept.
