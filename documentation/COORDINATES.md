# Coordinates

Which coordinates are in which file, and what they are coordinates of. `catalog/coordinate-systems.json`
lists the systems. A manifest names the first two of them, and of the others those that its packages use.

| System | Where it is used |
|---|---|
| EPSG:4326, WGS 84 | every `bounds` in the manifest: west, south, east, north, in degrees |
| EPSG:3857, WGS 84 / Pseudo-Mercator | tiles, and the grid of cells that packages are cut on |
| EPSG:4258, ETRS89 | the shapes of the borders: the source's own system, longitude and latitude in degrees |

## The systems of the context data

Shapes of other sources stay in the systems that their publishers chose, corner for corner: whoever compares them
with the original finds the same numbers. The borders are in ETRS89, which moves with the Eurasian plate, while
WGS 84 follows the global frame; the two drift apart by roughly 2.5 cm a year. That is nothing to a line that was
drawn for a map of 1:1,000,000.

The longitudes and latitudes of `bounds` are for choosing what to download. They are rounded outwards to seven
decimals of a degree and are no boundary of anything.

## The grid

Packages are cut on the tile pyramid of web maps, and so are the tiles inside tile packages. A cell is a
tile: zoom `z`, column `x` counted from the west, row `y` counted from the north, written `z{z}-{x}-{y}` in
the ids and file names of packages. The cell of a longitude and latitude at zoom `z` is

    x = floor((longitude + 180) / 360 * 2^z)
    y = floor((1 - asinh(tan(latitude)) / pi) / 2 * 2^z)        with the latitude as an angle in radians

A cell decides which file a record goes to and nothing else. Nothing is measured in this projection.

## Heights

Terrain packages hold the heights of the Copernicus GLO-30 model, which are heights above the EGM2008 geoid
of a surface, not of the ground. A satellite receiver gives heights above the ellipsoid. The two differ by
the height of the geoid, 29 to 47 m in Bulgaria, and a height from the one must never be compared with a
height from the other without it. Heights in the national system (BGS2005 height, EPSG:9669) are a third
thing, and no package converts to them.
