"""What is said to people: where the data comes from, under which terms, and whom to credit.

Three documents are written from a release's manifest and from nothing else, so they say of a release what
its manifest says, and the same three are written from the catalogue for the data as a whole:

    DATA_SOURCES.md     every source: publisher, address, licence, what may be done, how current, when retrieved
    DATA_LICENCES.md    every licence, the sources under it and what carries it
    ATTRIBUTION.md      the credits owed, layer by layer

No licence is given for a release as a whole, or for the data as a whole: there is none.

This module is published with the data and imports nothing.
"""

from __future__ import annotations

SOURCES, LICENCES, ATTRIBUTION = "DATA_SOURCES.md", "DATA_LICENCES.md", "ATTRIBUTION.md"
NAMES = (SOURCES, LICENCES, ATTRIBUTION)
# With what said of its right of redistribution a source may be in what is published. Every other word keeps it out.
VERIFIED, UNCONFIRMED = "verified", "unconfirmed"
GIVEN_OUT = (VERIFIED, UNCONFIRMED)

_OWED = (
    "Whoever shows this data or passes it on owes these credits where the data is shown, and passes on with it the",
    "terms in DATA_LICENCES.md. Where a credit can be a link, it leads to the address under it: some of the terms ask",
    "for that.",
    "",
    "**None of the data is as its source gave it.** All of it was cut into packages and brought into another form. Some",
    "licences, CC BY 4.0 among them, want that said along with the credit.",
)
_IN_THE_CORNER = "In the corner of a map, with the whole credit one touch away"
_VERIFIED = (
    "Where redistribution or commercial use is `verified`, the publisher's own terms allow it, in the words that are",
    "quoted below the table.",
)
_UNCONFIRMED = (
    "Where redistribution is `unconfirmed`, the publisher gives the data to everybody and names no terms for it, and has",
    "not said that it may be passed on. It is here on the word of whoever publishes these releases, for the reasons under",
    "its table, and is taken out when the publisher asks for that: the README of the repository says how.",
)
_NOT_FOR_MONEY = ("Where commercial use is `unverified`, nothing that the publisher says allows it.",)


def _cell(text: str) -> str:
    """Text as one cell of a table."""
    return text.replace("|", "\\|").replace("\n", " ")


def _named(entry: dict) -> str:
    return f"{entry['name']} (`{entry['id']}`)"


def _titled(entry: dict) -> str:
    return f"{entry['title']['en']} / {entry['title']['bg']} (`{entry['id']}`)"


def _licence(source: dict) -> str:
    """A source's licence by its name, with the address of its text where there is one."""
    licence = source["licence"]
    return licence["name"] + (f", {licence['url']}" if licence["url"] else "")


def _section(source: dict, more: list[tuple[str, str]]) -> list[str]:
    """One source: its terms, then what only this document knows of it."""
    rows = [
        ("Publisher", source["publisher"]),
        ("Address", source["url"]),
        ("Licence", _licence(source)),
        ("Redistribution", source["redistribution"]),
        ("Commercial use", source["commercialUse"]),
        ("Share-alike", "yes" if source["shareAlike"] else "no"),
        ("Credit", f"{source['attribution']} ({'required' if source['attributionRequired'] else 'not required'})"),
        *([(_IN_THE_CORNER, source["shortAttribution"])] if source.get("shortAttribution") else []),
        *more,
    ]
    lines = [f"## {_named(source)}", "", "| | |", "|---|---|"]
    lines += [f"| {name} | {_cell(value)} |" for name, value in rows]
    return [*lines, "", *([source["notes"], ""] if source.get("notes") else [])]


def _words(sources: list[dict]) -> list[str]:
    """What the words in the tables of these sources mean. A word that none of them has is not explained."""
    return [
        *_VERIFIED,
        *(_UNCONFIRMED if any(source["redistribution"] == UNCONFIRMED for source in sources) else ()),
        *(_NOT_FOR_MONEY if any(source["commercialUse"] == "unverified" for source in sources) else ()),
    ]


def _withdrawn(manifest: dict) -> list[str]:
    """What a release says to be given out no longer, a paragraph for each time that something was withdrawn."""
    lines = []
    for one in manifest.get("withdrawn", []):
        lines += [
            f"**{', '.join(map(_titled, one['layers']))}: given out no longer since {one['since']}.** "
            f"{one['reason']['en']} / {one['reason']['bg']} Whoever holds packages of it is asked to delete them.",
            "",
        ]
    return lines


def _licences(sources: list[dict], carried: str, carrying) -> list[str]:
    """Every licence with the sources under it. `carrying` says, for a licence's name, what carries it."""
    by_name: dict[str, list[dict]] = {}
    for source in sources:
        by_name.setdefault(source["licence"]["name"], []).append(source)
    lines = []
    for name, under in sorted(by_name.items()):
        addresses = list(dict.fromkeys(source["licence"]["url"] for source in under if source["licence"]["url"]))
        lines += [
            f"## {name}",
            "",
            *([f"- Terms: {address}" for address in addresses] or ["- Terms: no address is given for them."]),
            f"- Sources under it: {', '.join(_named(source) for source in under)}",
            f"- {carried}: {carrying(name)}",
            f"- Share-alike: {'yes' if any(source['shareAlike'] for source in under) else 'no'}",
            "",
        ]
    return lines


def _credits(layers: list[dict], sources: list[dict], made_from) -> list[str]:
    """The credits of each layer, each with where it leads and the licence behind it. `made_from` says, for a
    layer's id, the ids of the sources it is made from. Of sources with the same credit the first says where to."""
    by_id = {source["id"]: source for source in sources}
    lines = []
    for layer in layers:
        owed: dict[str, list[dict]] = {}
        for identifier in made_from(layer["id"]):
            owed.setdefault(by_id[identifier]["attribution"], []).append(by_id[identifier])
        lines += [f"## {_titled(layer)}", ""]
        for credit, whose in owed.items():
            lines += [
                f"- {credit}" + ("" if any(source["attributionRequired"] for source in whose) else " (not required)"),
                f"  - Leads to {whose[0]['url']}",
                *(f"  - Licence: {licence}" for licence in dict.fromkeys(map(_licence, whose))),
            ]
        lines += [""]
    return lines


def _count(manifest: dict, source: str | None = None, licence: str | None = None) -> str:
    """How many packages are made from a source or carry a licence, by type."""
    by_type: dict[str, int] = {}
    for package in manifest["packages"]:
        if (source is None or source in package["sourceIds"]) and (licence is None or licence in package["licences"]):
            by_type[package["type"]] = by_type.get(package["type"], 0) + 1
    return ", ".join(f"{count} of {kind}" for kind, count in sorted(by_type.items())) or "none"


def _encoded(documents: dict[str, list[str]]) -> dict[str, bytes]:
    return {name: "\n".join(lines).encode("utf-8") for name, lines in documents.items()}


def write(manifest: dict) -> dict[str, bytes]:
    """The documents of a release, by file name, as the bytes they are published as."""
    version, sources = manifest["datasetVersion"], manifest["sources"]
    warning = []
    if manifest["distribution"] != "public":
        unverified = [source["id"] for source in sources if source["redistribution"] not in GIVEN_OUT]
        warning = [
            "**This release must not be published.**"
            + (f" It holds data whose right of redistribution is not verified: {', '.join(unverified)}." if unverified else ""),
            "",
        ]
    described = [
        f"# Sources of the data in release {version}",
        "",
        f"Written from the release's manifest of {manifest['generatedAt']}. Every source has its own terms: nothing said",
        "of one source here applies to another.",
        "",
        *_words(sources),
        "",
        *warning,
        *_withdrawn(manifest),
    ]
    for source in sources:
        described += _section(source, [
            ("Data current to", source["updatedAt"] or "not recorded"),
            ("Retrieved", source["retrievedAt"] or "not recorded"),
            ("Packages made from it", _count(manifest, source=source["id"])),
        ])
    licensed = [
        f"# Licences of the data in release {version}",
        "",
        "No licence covers this release as a whole. Each package carries the licences of the sources it is made from,",
        "named in the manifest under `licences`; the sources are described in DATA_SOURCES.md.",
        "",
        *warning,
        *_licences(sources, "Packages that carry it", lambda name: _count(manifest, licence=name)),
    ]

    def made_from(layer: str) -> list[str]:
        used = [source for package in manifest["packages"] if layer in package["layers"] for source in package["sourceIds"]]
        return list(dict.fromkeys(used))

    credited = [f"# Credits owed for the data in release {version}", "", *_OWED, "", *_credits(manifest["layers"], sources, made_from)]
    return _encoded({SOURCES: described, LICENCES: licensed, ATTRIBUTION: credited})


def write_for_catalogue(sources: list[dict], layers: list[dict], datasets: list[dict]) -> dict[str, bytes]:
    """The documents of the data as a whole, written from the catalogue of what is given out."""
    described = [
        "# Sources of the data",
        "",
        "Written from the catalogue of sources, `catalog/sources.json`. Every source has its own terms: nothing said of",
        "one source here applies to another. What a release holds of each source, and how current it is there, is said",
        "by the DATA_SOURCES.md of that release.",
        "",
        *_words(sources),
        "**No release holds anything of a source with any other word on its redistribution than these.**",
        "",
    ]
    for source in sources:
        used = [_titled(dataset) for dataset in datasets if source["id"] in dataset["sourceIds"]]
        described += _section(source, [("Data made from it", ", ".join(used) or "none")])

    def carrying(licence: str) -> str:
        under = {source["id"] for source in sources if source["licence"]["name"] == licence}
        return ", ".join(_titled(dataset) for dataset in datasets if under.intersection(dataset["sourceIds"])) or "none"

    licensed = [
        "# Licences of the data",
        "",
        "No licence covers the data as a whole, and none covers a release as a whole. Each package carries the licences",
        "of the sources it is made from, named in the manifest under `licences`; the sources are described in",
        "DATA_SOURCES.md.",
        "",
        *_licences(sources, "Data that carries it", carrying),
    ]

    def made_from(layer: str) -> list[str]:
        return list(dict.fromkeys(source for dataset in datasets if layer in dataset["layers"] for source in dataset["sourceIds"]))

    credited = [
        "# Credits owed for the data",
        "",
        *_OWED,
        "",
        "The credits a release owes are in its own ATTRIBUTION.md and, package by package, in its manifest.",
        "",
        *_credits(layers, sources, made_from),
    ]
    return _encoded({SOURCES: described, LICENCES: licensed, ATTRIBUTION: credited})
