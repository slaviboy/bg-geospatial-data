# Releases

How the data is published, how a reader gets from an address to a file it can trust, and how anyone checks
a release. [DATA_FORMATS.md](DATA_FORMATS.md) describes the files; this page describes the way through them.

## Where things are

Everything is an asset of a release of this repository, at addresses that never change:

    <releases>/download/<tag>/<file>        every asset of every release, old ones included
    <releases>/latest/download/<file>       that file of the newest head release

`<releases>` is `https://github.com/slaviboy/bg-geospatial-data/releases`. No address needs credentials, and none is found
by asking an API: a reader builds every address from the manifest. A request is answered with a redirect to
where the file is stored; readers follow redirects, and resume an interrupted download with a range request to
the same address.

There are two kinds of release:

- **A head release**, `data-<version>`, one for every dataset version. It holds the manifest, the same packed,
  its checksum, its signature, the release's information and the three documents, and no package. The newest
  head release is the repository's latest release.
- **Package releases**, named in the manifest. A package that is new in a version is in a release of that
  version; a package that did not change stays in the release it was first published in. Old releases are
  never changed, and are removed only where something is [withdrawn](#what-is-withdrawn), so a manifest of any
  version can still be followed.

## From an address to a file that can be trusted

1. Fetch `latest/download/manifest.json` and `latest/download/manifest.json.sig`. Whoever wants to fetch less
   takes `manifest.json.gz` and unpacks it, to no more than the 16 MiB that a manifest can have.
2. Check the signature over the manifest's bytes exactly as they arrived, or as they were unpacked, with a public
   key the reader had before it asked. Stop if it does not hold. Only then parse the manifest.
3. Choose packages ([OFFLINE_PACKAGES.md](OFFLINE_PACKAGES.md)) and fetch each from
   `download/<release>/<file>`.
4. Compare each file's size and SHA-256 with the manifest before using it.

The signature is what makes the rest hold: the checksums are only as good as the manifest that states them.
A reader that keeps the manifest it last accepted can work without a network, and asks for a newer one when
it has one.

**The key.** The manifest is signed with a private key that is kept away from this repository and away from
any application. The public key is `keys/manifest-signing-key.pub`. A reader takes it once, before it reads any
release, and keeps it: an application has it built in. No reader takes a key from a release, or fetches it anew
together with one, because whoever could change a release here could change that file as well.

## What is withdrawn

Data can be taken back, because its publisher asks for that or an authority does. Then a new version is published
whose manifest has `withdrawn`: which layers, since when, and why, in Bulgarian and in English. No package of it is of
such a layer. The releases that hold their packages are deleted, and so are the head releases that list them: whoever
follows a manifest of an earlier version finds that those addresses answer with 404.

What was downloaded nobody can take back, so everybody who keeps packages, on a phone or on a server, is asked to do
three things:

- to look for a newer manifest once a day where there is a network. The redirect of `latest/download/manifest.json`
  names the newest version, so it takes one short request to learn that there is none;
- to delete every package of a layer that is withdrawn, of whatever version;
- to show the reason to the people who used it.

What people drew and measured themselves is theirs, and stays. A layer that is given out again is no longer in
`withdrawn`, and its packages are all of a later version.

## Checking a release

With Python 3.10 or newer, and with `KEY.pub` for the public key as you have kept it:

    python3 -m venv .venv && . .venv/bin/activate
    python3 -m pip install -r scripts/requirements.txt

    # the newest release, read from where it is published, every package included
    python3 scripts/verify-packages.py https://github.com/slaviboy/bg-geospatial-data/releases --public-key KEY.pub

    # one release, its own files only
    python3 scripts/verify-packages.py https://github.com/slaviboy/bg-geospatial-data/releases --public-key KEY.pub \
        --tag data-2027.01.1 --head-only

    # the newest head release as this repository keeps it
    python3 scripts/verify-packages.py releases --public-key KEY.pub --head-only

The script answers with 0 when the release is sound, with 1 and a list when something is wrong with it, and
with 2 when it could not look. It checks the manifest against its checksum, its signature and the contract
(the schemas, and what a schema cannot say: that every package's licences are those of its sources, that
what a package needs is there, that no release holds more files than it can, and so on), the documents
against the sizes and checksums in the release's information, and every package against the manifest, as
downloaded and as unpacked. A package of context data or of pictures is opened as well, to see that what is in
it is what the manifest and [DATA_FORMATS.md](DATA_FORMATS.md) say. Read from an address, a package is fetched
to a temporary file, looked at and removed, one at a time.

**What the signature covers** is the manifest, and through it every package. It does not cover
`release-info.json` and the three documents. They say again, for people, what the manifest says, and their
checksums find a file that was damaged or forgotten, not one that somebody changed on purpose. So where it
matters whose the data is, under which terms, and whom to credit, the manifest is what counts.

`scripts/generate-checksums.py FOLDER` writes the SHA-256 of every file of the releases in a folder, which has to
be laid out as above, `download/<tag>/<file>`. It writes them in the form that `sha256sum --check` reads, for
whoever is to compare the files without Python.

## Keeping a part of a release elsewhere

A release can be mirrored whole by copying its files into the same layout. A server answers
`latest/download/<file>` with that file of the newest head release. A folder that is read with these scripts has a
file `latest` instead, of one line, with the tag of that release.

To serve a part of a release, such as one region, put the chosen packages into a folder under
`download/<release>/<file>` and run, with the version that the manifest has,

    python3 scripts/generate-manifest.py FOLDER --from manifest.json --public-key YOUR-KEY.pub \
        --output FOLDER/download/data-<version>

It writes a head release for exactly the packages that are there: the manifest, the same packed, its checksum, the
release's information and the documents. It refuses when a file is not the one the manifest describes, or when a
package is there without the packages it needs. The manifest it writes is not signed. Sign it with your own
key, as an ECDSA signature over P-256 with SHA-256, in DER, written as one line of Base64 into
`manifest.json.sig`, and give your readers your public key: a part of a release is your release, and the
key of the release it came from does not vouch for it.

The terms of every source apply to a mirror as they do here. The documents written beside the manifest say
what they are.

## Publishing a release

For whoever maintains this repository. The data is built and signed elsewhere; what arrives here is a folder in
the layout above.

1. Check the folder before anything leaves it: `scripts/verify-packages.py FOLDER --public-key KEY.pub`, with
   the public key that readers carry. The manifest must say `"distribution": "public"`; nothing else is ever
   published.
2. For every release that `release-info.json` lists and that does not exist yet, create the release, upload its
   assets, and do not mark it as the latest. Existing releases are not touched.
3. Create the head release `data-<version>` with its eight files, and only then mark it as the latest. Until
   that moment every reader still gets the manifest before it, and every address in that manifest still works.
4. Read it back from where it is published:
   `scripts/verify-packages.py https://github.com/slaviboy/bg-geospatial-data/releases --public-key KEY.pub`.
5. Copy the head release's eight files into `releases/download/data-<version>/`, write its tag into
   `releases/latest`, add the entry to `CHANGELOG.md`, and commit.

No package, archive or database is ever committed. The history of this repository holds text, and of packed files
the manifests alone.

## What a release never does

- It never changes a file that was published. A correction is a new version.
- It never takes the place of another. A release is removed only where something in it is
  [withdrawn](#what-is-withdrawn).
- It never holds data of a source whose redistribution the catalogue calls `unverified` or `prohibited`, nor anything
  of who owns what.
