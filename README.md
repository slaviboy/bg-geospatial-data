# bg-geospatial-data

Geospatial data of Bulgaria, cut into packages that an application downloads once and then uses with no
network: a base map, terrain heights, a picture of the ground from a satellite, a copy of the cadastral map, and, as
context data, what other sources know of the land, from what covers it to its soil and to how strongly it may shake.

No public authority has made or checked these packages, and none of them is an official document. Of all of them only
the cadastral map shows parcels. The others are far too coarse to measure one by.

## Why there is a copy of the cadastral map here

**Only what is already public.** Everything in it comes from the files that the Geodesy, Cartography and Cadastre
Agency gives to everybody, without an account, on its [open data page](https://kais.cadastre.bg/bg/OpenData). The
boundaries are as the agency published them. Free-text entries that could name a person are left out.

**Why we publish it**

- To help people: our app is completely free, and with it anybody can find their parcel, even without internet.
- We make no profit from the app or from this data.
- The app's users get the data quickly.
- They put no load on the agency's servers.

**We remove it when asked.** If the agency or another authority asks, we will take down this data, or this whole
repository, at any time. Write to [the issues page of this repository](https://github.com/slaviboy/bg-geospatial-data/issues).

**What it is not.** The agency has not reviewed or confirmed this copy, and its page names no licence. The data is for
information only and replaces no official document.

## Защо тук има копие на кадастралната карта

**Само това, което вече е публично.** Всичко в него идва от файловете, които Агенцията по геодезия, картография и
кадастър предоставя на всички, без регистрация, на страницата си
[„Отворени данни“](https://kais.cadastre.bg/bg/OpenData). Границите са такива, каквито ги е публикувала Агенцията.
Свободни текстове, които биха могли да съдържат имена на хора, са премахнати.

**Защо го публикуваме**

- За да помагаме на хората: приложението ни е напълно безплатно и с него всеки може да намери имота си, дори без
  интернет.
- Не печелим нито от приложението, нито от тези данни.
- Потребителите на приложението получават данните бързо.
- Те не натоварват сървърите на Агенцията.

**Премахваме го при поискване.** Ако Агенцията или друг държавен орган поиска, ще свалим тези данни или цялото
хранилище по всяко време. Пишете на
[страницата за съобщения на това хранилище](https://github.com/slaviboy/bg-geospatial-data/issues).

**Какво не е.** Агенцията не е преглеждала и не е потвърждавала това копие, а на страницата ѝ не е посочен лиценз.
Данните са с информативен характер и не заменят официален документ.

## What is here

No data is in this repository's history. The packages are assets of its releases. What is tracked here says
what the packages are, where their content comes from, and how anyone can check them.

| Path | What it is |
|---|---|
| `DATA_SOURCES.md` | every source: its publisher, its licence, what may be done with it |
| `DATA_LICENCES.md` | every licence, with the sources under it and the data that carries it |
| `ATTRIBUTION.md` | the credits owed, layer by layer |
| `CHANGELOG.md` | what each release changed |
| `PRIVACY.md` | what the app that reads this data does with the data of its users · политика за поверителност на приложението |
| `catalog/` | the same in a form a program reads: sources, datasets, layers, coordinate systems, the grid |
| `schema/` | JSON Schemas of the manifest, of a package's entry in it, of a release's information, and of what a package of context data or of pictures says of itself |
| `documentation/` | the file formats, the coordinate systems, how packages are cut, how releases work |
| `scripts/` | checks anyone can run: verify a release, write its checksums, keep a part of it elsewhere |
| `releases/` | the manifest, checksum, signature and documents of every release, as they were published |
| `keys/` | the public key that every manifest is signed with |

## Every source has its own terms

No licence covers the data as a whole, and none covers a release as a whole. Each package carries the
licences and the credits of the sources it is made from, and its entry in the manifest names them. Read
`DATA_SOURCES.md` before using the data for anything, and `ATTRIBUTION.md` before showing it to anyone.

A source is here only where its publisher's own terms allow that it is passed on, and `DATA_SOURCES.md` quotes the
words that say so, with the day on which they were read. The one exception is the cadastral map. Its publisher names
no terms and has not said that it may be passed on, so `DATA_SOURCES.md` calls its redistribution `unconfirmed`, and
says what its page and the laws say.

**The packages of the base map are made from OpenStreetMap and are offered under its own licence**, the
[Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Whoever makes another database
from them and passes it on does that under the same licence.

**None of the data is as its source gave it.** Everything was cut into packages and brought into another form. What
was done to each layer of context data and to the picture of the ground is in `catalog/context.json` under
`changes`, and in each of their packages; how the base map and the heights are made is in
`documentation/DATA_FORMATS.md`. Some licences, CC BY 4.0 among them, want that said along with the credit.

## Reading a release

Everything is fetched without credentials, from addresses that do not change:

    https://github.com/slaviboy/bg-geospatial-data/releases/latest/download/manifest.json
    https://github.com/slaviboy/bg-geospatial-data/releases/latest/download/manifest.json.sig
    https://github.com/slaviboy/bg-geospatial-data/releases/download/<release>/<file>

The manifest lists every package with the release it is in, its size, its SHA-256, its bounds and what it
needs; `documentation/RELEASES.md` says how a reader gets from the manifest to a file it can trust, and
`documentation/OFFLINE_PACKAGES.md` how to choose the packages for an area and know the size of the download
before it starts.

## Checking a release

With Python 3.10 or newer, in a copy of this repository:

    python3 -m venv .venv && . .venv/bin/activate
    python3 -m pip install -r scripts/requirements.txt
    python3 scripts/verify-packages.py https://github.com/slaviboy/bg-geospatial-data/releases \
        --public-key keys/manifest-signing-key.pub

This reads the newest release as a stranger would and lists everything that is wrong with it: the manifest
against its checksum, its signature and the contract, the documents against the release's information, and
every package against the manifest. It downloads all of them for that, about 6 GB, one at a time; with
`--head-only` it reads the manifest and what lies beside it, and no package.

`keys/manifest-signing-key.pub` is the key that the manifest must be signed with. Take it once and keep it. Whoever
could change a release here could change that file as well, so a key that is fetched anew together with a release
proves nothing about that release.

## This repository itself

The scripts, the schemas and the documentation have no licence of their own. They are here so that anyone can check
the data with them. That says nothing about the data: each source has the terms that `DATA_LICENCES.md` names.
