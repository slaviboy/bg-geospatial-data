# Sources of the data in release 2026.12.2

Written from the release's manifest of 2026-12-31T18:52:30Z. Every source has its own terms: nothing said
of one source here applies to another.

Where redistribution or commercial use is `verified`, the publisher's own terms allow it, in the words that are
quoted below the table.
Where redistribution is `unconfirmed`, the publisher gives the data to everybody and names no terms for it, and has
not said that it may be passed on. It is here on the word of whoever publishes these releases, for the reasons under
its table, and is taken out when the publisher asks for that: the README of the repository says how.
Where commercial use is `unverified`, nothing that the publisher says allows it.

## Cadastral map and cadastral registers: open data of the KAIS portal (`kais-cadastre`)

| | |
|---|---|
| Publisher | Agency for Geodesy, Cartography and Cadastre (Агенция по геодезия, картография и кадастър) |
| Address | https://kais.cadastre.bg/bg/OpenData |
| Licence | No licence stated by the publisher |
| Redistribution | unconfirmed |
| Commercial use | unverified |
| Share-alike | no |
| Credit | © Агенция по геодезия, картография и кадастър (required) |
| In the corner of a map, with the whole credit one touch away | © АГКК |
| Data current to | 2026-12-28T20:05:06Z |
| Retrieved | 2026-12-29T09:03:47Z |
| Packages made from it | 2787 of cadastre |

The agency gives these files to everybody, without an account, on its page of open data. That page names no licence, no conditions and no form of attribution, and its footer reserves all rights; the line above only names the publisher. Read on 2026-12-30: Article 57(3) of the Cadastre and Property Register Act, in force since 9 February 2026, wants the agency's consent for every use of its data that no law provides for. Commission Implementing Regulation (EU) 2023/138 names buildings and cadastral parcels, and not the units in buildings, among the data that public bodies give out under CC BY 4.0 or a licence that asks for no more, and the Access to Public Information Act has such data given out for re-use free of charge. Which of them decides is for the agency to say, and it has not been heard on that. The owner of these releases, who earns nothing with them, decided on 2026-12-31 to give out packages built from these files all the same, so that the people who use the application get them quickly and put no load on the agency's servers. They are taken out when the agency or another authority asks for that; the README of the repository says where to write. The agency has not reviewed or confirmed them, and none of them is an official document.

## OpenStreetMap: the extract of Bulgaria (`osm`)

| | |
|---|---|
| Publisher | OpenStreetMap contributors; licensed by the OpenStreetMap Foundation; extract by Geofabrik GmbH |
| Address | https://www.openstreetmap.org/copyright |
| Licence | Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | yes |
| Credit | © OpenStreetMap contributors (required) |
| In the corner of a map, with the whole credit one touch away | © OpenStreetMap |
| Data current to | 2026-12-21T21:22:51Z |
| Retrieved | 2026-12-22T16:38:42Z |
| Packages made from it | 149 of basemap |

Read on 2026-12-23 at the source's own page: "You are free to copy, distribute, transmit and adapt our data, as long as you credit OpenStreetMap and its contributors. If you alter or build upon our data, you may distribute the result only under the same license." The data is fetched from download.geofabrik.de. The tiles that are made from it are taken for a derived database in the licence's sense: the packages of the base map are offered under this licence. Of the credit the OpenStreetMap Foundation accepts "© OpenStreetMap" on the map itself, seen without a touch and leading to openstreetmap.org/copyright (https://osmfoundation.org/wiki/Licence/Attribution_Guidelines, read on 2026-12-28).

## Water polygons derived from OpenStreetMap coastlines (`osm-water-polygons`)

| | |
|---|---|
| Publisher | OpenStreetMap contributors; processed by osmdata.openstreetmap.de (FOSSGIS e.V.); converted to GeoParquet by the Planetiler project |
| Address | https://osmdata.openstreetmap.de/data/water-polygons.html |
| Licence | Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | yes |
| Credit | © OpenStreetMap contributors (required) |
| In the corner of a map, with the whole credit one touch away | © OpenStreetMap |
| Data current to | 2026-12-16T06:09:14Z |
| Retrieved | 2026-12-22T16:37:50Z |
| Packages made from it | 149 of basemap |

Read on 2026-12-23 at the source's own page: "Data is copyright OpenStreetMap contributors and available under the ODbL." Planetiler 0.11.2 fetches it as https://planetiler.onthegomap.com/water_polygons.parquet.

## Centre lines of lakes derived from OpenStreetMap (`osm-lakelines`)

| | |
|---|---|
| Publisher | OpenStreetMap contributors; computed by the osm-lakelines project (Lukas Martinelli); converted to GeoParquet by the Planetiler project |
| Address | https://github.com/lukasmartinelli/osm-lakelines |
| Licence | Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | yes |
| Credit | © OpenStreetMap contributors (required) |
| In the corner of a map, with the whole credit one touch away | © OpenStreetMap |
| Data current to | 2026-11-11T10:40:05Z |
| Retrieved | 2026-12-22T16:37:49Z |
| Packages made from it | 149 of basemap |

The project's code is under the MIT licence (its LICENSE file, read on 2026-12-23); its data is computed from OpenStreetMap and stays under the ODbL, as the notice of Planetiler 0.11.2 states ("OSM Lakelines: MIT, data from OSM ODBL"). Planetiler 0.11.2 fetches it as https://planetiler.onthegomap.com/lake_centerline.parquet.

## Natural Earth (`natural-earth`)

| | |
|---|---|
| Publisher | Natural Earth (naturalearthdata.com) |
| Address | https://www.naturalearthdata.com/ |
| Licence | Public domain, https://www.naturalearthdata.com/about/terms-of-use/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | Made with Natural Earth (not required) |
| Data current to | 2022-05-13T23:11:17Z |
| Retrieved | 2026-12-22T16:37:50Z |
| Packages made from it | 149 of basemap |

Read on 2026-12-23 at the source's terms of use: "All versions of Natural Earth raster + vector map data found on this website are in the public domain." "No permission is needed to use Natural Earth. Crediting the authors is unnecessary." Used for the lowest zooms of the base map; fetched from naciscdn.org/naturalearth.

## OpenMapTiles: the schema of the base map's vector tiles (`openmaptiles`)

| | |
|---|---|
| Publisher | MapTiler.com and OpenMapTiles contributors |
| Address | https://openmaptiles.org/ |
| Licence | Creative Commons Attribution 4.0 (the schema's design), https://creativecommons.org/licenses/by/4.0/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | © OpenMapTiles (required) |
| In the corner of a map, with the whole credit one touch away | OpenMapTiles |
| Data current to | not recorded |
| Retrieved | 2026-12-23T03:40:44Z |
| Packages made from it | 149 of basemap |

Not data but the design the tiles follow. Read on 2026-12-23 in the project's LICENSE.md: "Products or services using maps derived from OpenMapTiles schema need to visibly credit \"OpenMapTiles.org\" or reference \"OpenMapTiles\" with a link to http://openmaptiles.org/." "For a browsable electronic map based on OpenMapTiles and OpenStreetMap data, the credit should appear in the corner of the map." The tiles are made by Planetiler 0.11.2 (Apache licence 2.0) with its OpenMapTiles profile (BSD 3-clause).

## Copernicus DEM GLO-30 (Copernicus WorldDEM-30): a surface model at 30 metres (`copernicus-glo30`)

| | |
|---|---|
| Publisher | European Space Agency and the European Union (Copernicus programme); produced by Airbus Defence and Space GmbH |
| Address | https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM |
| Licence | Licence for the use of the Copernicus WorldDEM-30 by the general public, https://dataspace.copernicus.eu/sites/default/files/media/files/2025-06/copernicus_contributing_mission_data_access_v2_cop_dem_licenses.pdf |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30. (required) |
| In the corner of a map, with the whole credit one touch away | Copernicus WorldDEM-30 |
| Data current to | 2022-05-09T14:24:15Z |
| Retrieved | 2026-12-29T08:00:19Z |
| Packages made from it | 70 of terrain |

Read on 2026-12-23 in the licence document: Article 3, "The rights granted under this Licence are worldwide and without limitation in time"; Article 4, the rights of "(a) reproduction; (b) distribution; (c) communication to the General Public; (d) adaptation, modification and combination with other data and information"; Article 5, free of charge; no article limits the purpose of use. Article 6 requires the notice above for adapted data, the sentence on liability in any notice covering a distribution, that no endorsement be implied, and that whoever is allowed to distribute further is bound by the same. The heights are of the surface (roofs and treetops included), above the EGM2008 geoid. Tiles are fetched from the open-data bucket copernicus-dem-30m.

## ESA WorldCover 2021 v200: land cover of 10 metres (`esa-worldcover-2021`)

| | |
|---|---|
| Publisher | European Space Agency, WorldCover consortium; distributed by VITO |
| Address | https://esa-worldcover.org/en/data-access |
| Licence | Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium (required) |
| In the corner of a map, with the whole credit one touch away | © ESA WorldCover project 2021 |
| Data current to | 2021-12-31T00:00:00Z |
| Retrieved | 2026-12-29T08:17:55Z |
| Packages made from it | 70 of context |

Read on 2026-12-25 at the project's page on data access: "The ESA WorldCover product is provided free of charge, without restriction of use. For the full license information see the Creative Commons Attribution 4.0 International License." The credit above is the one that page asks for on a published map. The licence asks as well: "You must give appropriate credit, provide a link to the license, and indicate if changes were made." Publications are asked to cite Zanaga et al., ESA WorldCover 10 m 2021 v200. Of the map the page says that it "reaches an overall accuracy of 76.7%".

## Global Surface Water 1984-2024, version 1.5 (`jrc-global-surface-water`)

| | |
|---|---|
| Publisher | European Commission, Joint Research Centre (JRC) |
| Address | https://global-surface-water.appspot.com/download |
| Licence | Copernicus data policy: free of charge, without restriction of use, https://global-surface-water.appspot.com/download |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | Source: EC JRC/Google. Jean-Francois Pekel, Andrew Cottam, Noel Gorelick, Alan S. Belward, High-resolution mapping of global surface water and its long-term changes. Nature 540, 418-422 (2016), doi:10.1038/nature20584 (required) |
| In the corner of a map, with the whole credit one touch away | Source: EC JRC/Google |
| Data current to | 2024-12-31T00:00:00Z |
| Retrieved | 2026-12-25T06:28:31Z |
| Packages made from it | 70 of context |

Read on 2026-12-25 at the download page: "All data here is produced under the Copernicus Programme and is provided free of charge, without restriction of use. For the full license information see the Copernicus Regulation." That regulation, (EU) 2021/696, says in Article 53(1)(a): "Copernicus users may, on a free and worldwide basis, reproduce, distribute, communicate to the public, adapt, and modify all Copernicus data and Copernicus information and combine them with other data and information". On a published map the page asks for the words "Source: EC JRC/Google"; and "Publications, models and data products that make use of these datasets must include proper acknowledgement, including citing datasets and the journal article as in the following citation". The credit above is made of those words and of that citation. The page says as well that the years after 2015 were not validated like the first ones, and that a misfit of a pixel of 30 metres can occur between them. The layer of how often there was water was corrected on 10 November 2026: a copy from before that day has to be fetched again.

## Global Forest Change 2000-2025, version 1.13 (`hansen-gfc-2025`)

| | |
|---|---|
| Publisher | University of Maryland (Hansen et al.), with Google, USGS and NASA |
| Address | https://storage.googleapis.com/earthenginepartners-hansen/GFC-2025-v1.13/download.html |
| Licence | Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | Source: Hansen/UMD/Google/USGS/NASA (required) |
| Data current to | 2025-12-31T00:00:00Z |
| Retrieved | 2026-12-25T06:28:26Z |
| Packages made from it | 70 of context |

Read on 2026-12-25 at the download page: "This work is licensed under a Creative Commons Attribution 4.0 International License. You are free to copy and redistribute the material in any medium or format, and to transform and build upon the material for any purpose, even commercially. You must give appropriate credit, provide a link to the license, and indicate if changes were made." The credit above is the one the page asks for wherever the data are shown. It warns: "definitive area estimation should not be made using pixels counts from the forest loss layers", and says that the years before 2011 have not been worked out anew like the later ones. A loss may be felling, fire or storm; the data do not say that a felling was unlawful, and nothing that shows them may suggest it.

## SoilGrids 250 m, version 2.0 (`soilgrids-250m`)

| | |
|---|---|
| Publisher | ISRIC - World Soil Information |
| Address | https://docs.isric.org/globaldata/soilgrids/ |
| Licence | Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | SoilGrids 2.0, ISRIC - World Soil Information (Poggio et al., 2021), CC BY 4.0 (required) |
| In the corner of a map, with the whole credit one touch away | SoilGrids 2.0, ISRIC |
| Data current to | 2020-12-31T00:00:00Z |
| Retrieved | 2026-12-25T06:28:21Z |
| Packages made from it | 12 of context |

Read on 2026-12-25 in the documentation: "The SoilGrids maps are publicly available under the CC-BY 4.0 License". The licence asks as well: "You must give appropriate credit, provide a link to the license, and indicate if changes were made." No words of credit are asked for; the ones above name the paper of the data set, Poggio et al., SOIL 7, 217-240, 2021. The figures are what a model expects for squares of 250 metres, worked out from soil profiles of the whole world, with the two ends of the range in which it puts the true value in nine cases of ten: they say something of a region and not of one parcel.

## European Seismic Hazard Model 2020 (ESHM20) (`eshm20-seismic-hazard`)

| | |
|---|---|
| Publisher | European Facilities for Earthquake Hazard and Risk (EFEHR), ETH Zurich |
| Address | https://hazard.efehr.org/en/licenses-copyright/ |
| Licence | Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | Danciu L., Nandan S., Reyes C., Basili R., Weatherill G., Beauval C., Rovida A., Vilanova S., Sesetyan K., Bard P-Y., Cotton F., Wiemer S., Giardini D. (2021) - The 2020 update of the European Seismic Hazard Model: Model Overview. EFEHR Technical Report 001, v1.0.0, https://doi.org/10.12686/a15. Copyright © 2020, ETH Zurich (required) |
| In the corner of a map, with the whole credit one touch away | Copyright © 2020, ETH Zurich |
| Data current to | 2020-12-31T00:00:00Z |
| Retrieved | 2026-12-25T06:38:57Z |
| Packages made from it | 1 of context |

Read on 2026-12-25 at the page on licences: "All produces of the 2020 European Seismic Hazard Model are licensed under the Creative Commons Attribution 4.0 International License (CC BY)." "With this license you are free to share (copy and redistribute the material in any medium or format) and adapt (remix, transform, and build upon the material for any purpose, even commercially) provided you give appropriate credit (please make use of the citation provided for each work), provide a link to the license, and indicate if changes were made." The credit above is that citation with the notice asked for on maps. The model before this one, of 2013, has another licence and must not be mixed in. The figures are for rock (a velocity of shear waves of 800 m/s in the uppermost 30 metres). This is a model of research and not the zoning of the Bulgarian building code.

## EuroGlobalMap 2022, 1:1,000,000: country and districts (`euroglobalmap`)

| | |
|---|---|
| Publisher | EuroGeographics, for the national mapping and cadastral agencies; for Bulgaria the Geodesy, Cartography and Cadastre Agency |
| Address | https://www.mapsforeurope.org/datasets/euro-global-map |
| Licence | EuroGeographics Open Data Licence, https://www.mapsforeurope.org/licence |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | This dataset includes Intellectual Property from European National Mapping and Cadastral Authorities and is licensed on behalf of these by EuroGeographics. Original dataset is available for free at https://www.mapsforeurope.org. Terms of the licence available at https://www.mapsforeurope.org/licence (required) |
| In the corner of a map, with the whole credit one touch away | EuroGeographics |
| Data current to | 2021-12-31T00:00:00Z |
| Retrieved | 2026-12-25T07:21:34Z |
| Packages made from it | 1 of context |

Read on 2026-12-25 in the text of the licence: "The Licensor grants You a worldwide, royalty-free, perpetual, non-exclusive licence to exercise the rights (reproduction, communication to the public, adaptation, distribution, extraction and reutilisation) in the Dataset, subject to the conditions and restrictions below." It covers "any act for any legal purpose, including commercial exploitation restricted by copyright or database rights". The credit above has to go with every use, and the duty travels on: "You must include the same acknowledgement requirement in any sub-licences that you grant, and a requirement that any further sub-licences do the same." The data must not be distorted and nothing may make them look official. The licensor may stop offering them under these terms: "Any continued use will be at your own risk." The user guide in the archive says as well: "EGM is provided under an open data license and may be used for any legal purpose, including commercial exploitation". This is edition 2022.2, as the French mapping agency IGN offers it for download; the newest one is at the address above. Borders of municipalities and of the lands of settlements are not in it.

## ESA WorldCover: composite of the Sentinel-2 pictures of 2021, of 10 metres (`esa-worldcover-s2-2021`)

| | |
|---|---|
| Publisher | European Space Agency, WorldCover consortium; distributed by VITO |
| Address | https://esa-worldcover.org/en/data-access |
| Licence | Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ |
| Redistribution | verified |
| Commercial use | verified |
| Share-alike | no |
| Credit | © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium (required) |
| In the corner of a map, with the whole credit one touch away | © ESA WorldCover project 2021 |
| Data current to | 2021-12-31T00:00:00Z |
| Retrieved | 2026-12-29T12:01:11Z |
| Packages made from it | 136 of imagery |

Read on 2026-12-25 at the project's page on data access, which describes the map and the yearly composites and says below them: "The ESA WorldCover product is provided free of charge, without restriction of use. For the full license information see the Creative Commons Attribution 4.0 International License." The registry of the bucket that the composites are in (https://registry.opendata.aws/esa-worldcover-vito-composites/) gives their licence as "CC-BY 4.0", and so does each file. The credit above is the one that the project's page asks for on a published map. The licence asks as well: "You must give appropriate credit, provide a link to the license, and indicate if changes were made." The registry calls it "A Sentinel-2 RGBNIR yearly median composite for bands B02, B03, B04, B08": the middle value of a year, and no photograph of a day.
