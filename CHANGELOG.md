# Changes

What each release of the data changed, newest first. An entry names the dataset version, the sources that
were retrieved again and how current each of them is, the packages that are new or different, and anything a
reader of an earlier release has to do. Packages that did not change keep their version, their file and
their address, and are not listed.

## data-2026.12.2, 2026-12-31

The cadastral map is new: the parcels of the whole country, the buildings, and the units in them. Its publisher has not
confirmed that it may be passed on. Why it is here all the same, and that it is removed when they ask, is in `README.md`.

Its 2,787 packages have 3,757,184,766 bytes to download. The 579 packages of the release before have not changed.

| Layer | Packages | Bytes |
|---|---|---|
| Parcels (`parcels`) | 985 | 2,840,522,551 |
| Buildings (`buildings`) | 977 | 508,270,678 |
| Units in buildings (`units`) | 825 | 408,391,537 |

They are made from this source:

| Source | Current to | Retrieved |
|---|---|---|
| Cadastral map and cadastral registers: open data of the KAIS portal (`kais-cadastre`) | 2026-12-28 | 2026-12-29 |

No reader of the earlier release has to do anything: its packages keep their addresses.

## data-2026.12.1, 2026-12-30

The first release. All of its 579 packages are new, 2,178,694,365 bytes to download:

| Layer | Packages | Bytes |
|---|---|---|
| Base map (`basemap`) | 149 | 238,189,568 |
| Terrain (`elevation`) | 70 | 655,284,224 |
| Land cover from satellite, 2021 (`land-cover`) | 70 | 579,543,040 |
| Surface water, 1984 to 2024 (`surface-water`) | 70 | 38,270,976 |
| Tree cover loss by year, 2001 to 2025 (`tree-cover-loss`) | 70 | 26,428,416 |
| Soil: acidity (pH) (`soil-ph`) | 3 | 4,332,544 |
| Soil: clay (`soil-clay`) | 3 | 4,845,568 |
| Soil: organic carbon (`soil-carbon`) | 3 | 4,162,560 |
| Soil: stones (`soil-stones`) | 3 | 4,132,864 |
| Earthquake hazard (`earthquake-hazard`) | 1 | 65,536 |
| Borders of the country and the districts (`borders`) | 1 | 931,037 |
| Satellite image, composite of 2021 (`satellite`) | 136 | 622,508,032 |

They are made from these sources:

| Source | Current to | Retrieved |
|---|---|---|
| OpenStreetMap: the extract of Bulgaria (`osm`) | 2026-12-21 | 2026-12-22 |
| Water polygons derived from OpenStreetMap coastlines (`osm-water-polygons`) | 2026-12-16 | 2026-12-22 |
| Centre lines of lakes derived from OpenStreetMap (`osm-lakelines`) | 2026-11-11 | 2026-12-22 |
| Natural Earth (`natural-earth`) | 2022-05-13 | 2026-12-22 |
| OpenMapTiles: the schema of the base map's vector tiles (`openmaptiles`) | not recorded | 2026-12-23 |
| Copernicus DEM GLO-30 (Copernicus WorldDEM-30): a surface model at 30 metres (`copernicus-glo30`) | 2022-05-09 | 2026-12-29 |
| ESA WorldCover 2021 v200: land cover of 10 metres (`esa-worldcover-2021`) | 2021-12-31 | 2026-12-29 |
| Global Surface Water 1984-2024, version 1.5 (`jrc-global-surface-water`) | 2024-12-31 | 2026-12-25 |
| Global Forest Change 2000-2025, version 1.13 (`hansen-gfc-2025`) | 2025-12-31 | 2026-12-25 |
| SoilGrids 250 m, version 2.0 (`soilgrids-250m`) | 2020-12-31 | 2026-12-25 |
| European Seismic Hazard Model 2020 (ESHM20) (`eshm20-seismic-hazard`) | 2020-12-31 | 2026-12-25 |
| EuroGlobalMap 2022, 1:1,000,000: country and districts (`euroglobalmap`) | 2021-12-31 | 2026-12-25 |
| ESA WorldCover: composite of the Sentinel-2 pictures of 2021, of 10 metres (`esa-worldcover-s2-2021`) | 2021-12-31 | 2026-12-29 |
