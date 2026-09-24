# Published archive and repository status

**Zenodo version 2.1.0-rc1, published 24 September 2026.**

- Record: https://zenodo.org/records/22939679
- Version DOI: https://doi.org/10.5281/zenodo.22939679
- All-versions DOI: https://doi.org/10.5281/zenodo.22939678
- Base repository commit: `c06a21603abb1892258a030dd91a0abdb5db6ea6`.

The corresponding author explicitly approved publication of the reviewed files.
The deposited ZIP keeps the `2.1.0-rc1-REVIEW` filename and internal preparation-stage
status statements so that the approved contents and checksums remain unchanged.
Those statements describe the state when the package was prepared, not its current
publication status. There is no implied `v2.1.0` tag or GitHub release. The associated
manuscript is not included, and no journal acceptance is asserted.

## Published file checksums (SHA-256)

| File | SHA-256 |
|---|---|
| `semantic-similarity-stylometry-2.1.0-rc1-REVIEW.zip` | `e4495f1ddae151d27f43b2b2b98581f90912d9acdb230239c0604b0d49c35133` |
| `MANIFEST.csv` downloaded from Zenodo | `d8dd3bb994f5544cb73fd48408591ec28f24a4518e9774cb18993e5b5ecbba80` |

Zenodo also supplies `SHA256SUMS.txt`. Its ZIP contains 666 payload files plus its
manifest. All three uploaded files were verified against Zenodo's displayed MD5
checksums before publication and were present unchanged on the published page.

## GitHub versus the fixed archive

This repository adds the reviewed Latin script and permitted numerical outputs,
archive-verification utilities, corrected Figure 7, and reproducibility documentation
to the base commit. After Zenodo publication, its README, citation and status
documentation were updated with the real DOI and publication date. The repository's
`MANIFEST.csv` describes this checkout, not the immutable Zenodo ZIP. Text bytes are
preserved by `.gitattributes` so hash checks do not depend on checkout line endings.

Research inputs, cached representations and numerical outputs have not been changed
or rerun. Latin source texts, the manuscript, portraits and private review materials
remain excluded. The original local preparation copy and published ZIP are preserved.

See [release checklist](docs/RELEASE_CHECKLIST.md) for retained limitations and
separate manuscript follow-up items. Cite the version DOI for the deposited research
snapshot, not an unversioned claim that GitHub is byte-identical to it.
