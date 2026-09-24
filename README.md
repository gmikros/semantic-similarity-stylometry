# Robustness Analysis of Text Representation Methods for Authorship Attribution Under Controlled Topic Confounding

[![Code license: MIT](https://img.shields.io/badge/code%20license-MIT-blue.svg)](LICENSE)
[![Data license: CC BY 4.0](https://img.shields.io/badge/data%20license-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA)
[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/)
[![Made with stylo](https://img.shields.io/badge/stylometry-stylo%20(R)-success.svg)](https://github.com/computationalstylistics/stylo)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22939679.svg)](https://doi.org/10.5281/zenodo.22939679)

Reproducibility package for the manuscript by George Mikros, Radek Čech, Petra Mutlová,
and Ján Mačutek, prepared for submission to *IEEE Access*.

The benchmark tests whether authorship-attribution representations remain reliable when
author and topic signals increasingly compete. It compares:

1. Cosine Delta over most-frequent-word profiles
2. OpenAI `text-embedding-3-small`
3. spaCy `en_core_web_lg`
4. the purpose-built `StyleDistance/styledistance` style embedding model

The repository contains the five controlled corpora, precomputed document embeddings and
distance matrices, statistical analysis code, validation records, publication figures and
tables, and a bounded medieval Latin external check.

> **Published Zenodo archive: version 2.1.0-rc1, 24 September 2026.**
> Cite the fixed research snapshot using [10.5281/zenodo.22939679](https://doi.org/10.5281/zenodo.22939679).
> The manuscript and medieval Latin source texts are deliberately excluded.
> Statistical analyses were not rerun during this archival preparation.

GitHub includes the archived research materials plus post-publication citation and
status updates. The Zenodo ZIP retains its reviewed filenames and preparation-stage
metadata. See [archive status and checksums](ARCHIVE_STATUS.md) for the distinction
between this working repository and the immutable deposited snapshot. Publication of
the research materials does not imply journal acceptance or publication of the paper.

## Main findings

- In the balanced Scenario 3, OpenAI reaches 0.917 leave-one-out 1NN accuracy,
  StyleDistance 0.883, spaCy 0.867, and Cosine Delta 0.833. The pairwise differences are
  not statistically significant.
- StyleDistance exposes a local-global reliability split in Scenario 2: 0.983 1NN
  accuracy but only 0.001 ARI under average-linkage clustering.
- In topic-dominated Scenario 5, every representation fails at the nearest neighbor.
  Cosine Delta recovers author structure as the neighborhood expands, reaching 0.95 at
  k = 5 and 1.00 at k = 7. The embedding spaces do not show the same recovery.
- StyleDistance contributes a geometrically distinct representation, but its intended
  content independence does not prevent failure when cross-author topic twins dominate
  the local neighborhood.

StyleDistance's synthetic training includes same-content, different-style negatives.
The observed failure does not establish that Scenario 5 lies outside its training
contrasts or identify a causal training mechanism. Low matrix correlation establishes
disagreement between distance geometries, not complementary authorship evidence.

The Latin external check uses 65 reference samples and two questioned Orthographia
segments. De sacramento is securely attributed to Hus, and all four of its samples
remain in the primary reference set. The exclusion variant is only an exploratory
reference-composition check removing one Hus work. It is not an attribution-sensitivity
test of De sacramento. See [Latin corpus documentation](latin/README.md).

These results support a systems-oriented conclusion: attribution reliability cannot be
summarized by one accuracy value. Local attribution, neighborhood behavior, global
clustering, pair-type distances, and cross-representation agreement should be evaluated
together.

## Repository layout

```text
.
|-- Corpus/                         Controlled corpora for Scenarios 1-5
|-- Data/                           Original reference artifacts
|-- analysis/
|   |-- src/                        Reproducible Python analysis
|   |-- R/                          Cosine Delta pipeline using stylo
|   |-- output/                     Shipped embeddings, matrices, and validation records
|   `-- results/                     Core and extended statistical results
|-- paper/
|   `-- ieee-access/                Current publication figures and tables
|-- docs/                           Corpus-generation and prompt documentation
|-- latin/                          External-check script, input hashes, derived outputs
|-- tools/                          Optional corpus-generation helper
|-- environment/                    R dependency information
|-- reproduce.ps1                   Windows reproduction driver
|-- reproduce.sh                    macOS/Linux reproduction driver
|-- LICENSE                         MIT license for code
|-- LICENSE-DATA                    CC BY 4.0 license for data and figures
`-- CITATION.cff                    Citation metadata
```

## Benchmark conditions

| Scenario | Intra-author overlap | Inter-author overlap | Unique texts | Role |
|---|---:|---:|---:|---|
| 1 | 0.90 | 0.10 | 60 | High-separation baseline |
| 2 | 0.70 | 0.30 | 60 | High separation maintained |
| 3 | 0.50 | 0.50 | 59 | Balanced discriminative condition |
| 4 | 0.30 | 0.70 | 3 | Identical-text control |
| 5 | 0.10 | 0.90 | 60 | Topic-confounded collapse |

Each condition contains 60 documents assigned to three balanced virtual-author classes.
Scenario 3 contains one duplicated text pair, so it has 60 documents and 59 unique texts.
Scenario 4 intentionally contains only three unique source texts.
The supplied manuscript's Table I currently reports 60 unique texts for Scenario 3;
this differs from the archived inputs and stored table. The duplicate pair is
`Sc3_A_12` / `Sc3_A_16`. No inputs or manuscript text were altered to resolve it.

## Quick reproduction

For a read-only integrity check of this checkout or an extracted Zenodo archive
(standard-library Python only):

```bash
python tools/verify_archive.py
```

Each copy has its own `MANIFEST.csv`. Use the manifest from the same copy being
verified; GitHub documentation updates mean its hashes differ from the Zenodo
snapshot. The published ZIP checksum is recorded in [archive status](ARCHIVE_STATUS.md).

The commands below **rerun analyses and overwrite generated outputs**. Use a separate
working copy. They were not executed during this archival preparation. The installed
requirements are not a complete historical environment lock. See
[reproducibility levels and limitations](docs/REPRODUCIBILITY.md).

The shipped artifacts are sufficient to regenerate the statistical tables and most
figures without an OpenAI API key, GPU, or R installation.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r analysis/requirements.txt

python analysis/src/classify.py
python analysis/src/validate_styledistance_extension.py
python analysis/src/build_ieee_access_package.py
```

Generated publication assets are written to `paper/ieee-access/`. The StyleDistance
validation and provenance records are written to `analysis/output/`.

## Full regeneration from the corpora

Full regeneration additionally requires:

- `OPENAI_API_KEY` for `text-embedding-3-small`
- spaCy model `en_core_web_lg`
- R with `stylo` and `networkD3`
- internet access to download the pinned StyleDistance model revision

```bash
python -m spacy download en_core_web_lg
python analysis/src/run_all.py
python analysis/src/build_ieee_access_package.py
```

`run_all.py` also re-chunks Scenarios 1 and 2, changing files under `Corpus/`. Use
`--no-chunk` to retain the archived samples. Full regeneration makes paid API calls and
downloads external models; it is not necessary to inspect the archived results.

The StyleDistance model is pinned to immutable revision
`b7df5f0b0480773c097ba3121d83ca32b71015ca`. All 300 benchmark documents fit the
model's 512-token limit without truncation.

See [`analysis/README.md`](analysis/README.md) for script-level details and validation
instructions.

## Publication assets

- [Publication figures](paper/ieee-access/figures/)
- [Publication tables](paper/ieee-access/tables/)
- [StyleDistance provenance](analysis/output/styledistance_provenance.json)
- [StyleDistance validation](analysis/output/styledistance_validation.json)

## Citation

Mikros, G., Čech, R., Mutlová, P., and Mačutek, J. (2026).
*Robustness Analysis of Text Representation Methods for Authorship Attribution Under
Controlled Topic Confounding: Reproducibility Package* (Version 2.1.0-rc1) [Software].
Zenodo. https://doi.org/10.5281/zenodo.22939679

Machine-readable metadata are provided in [`CITATION.cff`](CITATION.cff). Cite the
associated paper separately when available. The version-specific DOI above identifies
the files used here; the [all-versions DOI](https://doi.org/10.5281/zenodo.22939678)
resolves to the latest archival version. No GitHub release or version tag is implied.

## Licensing

- Code and scripts: MIT License, see [`LICENSE`](LICENSE).
- Corpora, data, generated tables, and figures: Creative Commons Attribution 4.0
  International, see [`LICENSE-DATA`](LICENSE-DATA).

Existing licenses are retained. On 2026-09-24 the corresponding author confirmed all
authors' authorization for these licenses, including the Latin-derived outputs, and
confirmed that no corpus-provider agreement restricts their sharing. No license is
granted here for excluded Latin texts, third-party
training data or model weights. See [rights review](docs/RIGHTS_AND_PROVENANCE.md).
