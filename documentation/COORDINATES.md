# Coordinates

Which coordinates are in which file, and what they are coordinates of. `catalog/coordinate-systems.json`
lists the systems. A manifest names the first two of them, and of the others those that its packages use.

| System | Where it is used |
|---|---|
| EPSG:4326, WGS 84 | every `bounds` in the manifest: west, south, east, north, in degrees |
| EPSG:3857, WGS 84 / Pseudo-Mercator | tiles, and the grid of cells that packages are cut on |
| EPSG:7801, BGS2005 / CCS2005 | the shapes of the cadastre: the source's own system, in metres |
| EPSG:4258, ETRS89 | the shapes of the borders: the source's own system, longitude and latitude in degrees |

## The cadastre's own system

The cadastral map is published in the cadastral coordinate system 2005: a Lambert conformal conic projection
of the datum BGS2005, with its central meridian at 25°30′ E, standard parallels at 42° N and 43°20′ N, a
false easting of 500,000 m and a false northing of 4,725,824.3591 m at latitude 42.6678756833°. The first
coordinate is the northing in the system's own definition; in a GeoPackage, as in every GIS file, a point is
stored easting first.

The shapes in a cadastre package are the source's, corner for corner, in this system and in double
precision. They are not transformed, simplified or snapped, because areas, lengths and bearings computed
from them are only as good as they are. The source's own `AREA` and `PERIM` are areas and lengths in this
plane.

Two things follow for whoever measures:

- A length or an area in the plane is not the length or the area on the ground. The scale of the projection
  is 1 on the two standard parallels, smaller between them and larger outside. Say which one a figure is.
- BGS2005 is realised on ETRS89, which moves with the Eurasian plate, while WGS 84 follows the global frame;
  the two drift apart by roughly 2.5 cm a year. The EPSG database has no shift between them: its
  transformation EPSG:8890 takes latitude and longitude over unchanged and is declared accurate to one metre.
  Every longitude and latitude in a manifest was made that way, and nothing better than a metre is claimed
  for it. The shapes in the packages are not affected: they never left their own system.

## The systems of the context data

Shapes of other sources stay in the systems that their publishers chose, corner for corner, for the same reason:
whoever compares them with the original finds the same numbers. The borders are in ETRS89. What is said above of its
drift against WGS 84 holds for them too, and is nothing to a line that was drawn for a map of 1:1,000,000.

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
