# Analysis and reproducibility guide

This directory contains the executable analysis for the controlled authorship-attribution
benchmark. The pipeline compares four document representations:

1. Cosine Delta from the R package `stylo`
2. OpenAI `text-embedding-3-small` document embeddings
3. spaCy `en_core_web_lg` document vectors
4. `StyleDistance/styledistance` content-independent style embeddings

All evaluation is document-level. Each scenario contains 60 documents in three balanced
classes, with 20 documents per virtual author.

## Key scripts

| Script | Purpose |
|---|---|
| `src/chunk_corpus.py` | Split the source group texts for Scenarios 1 and 2 |
| `src/embed_openai.py` | Generate OpenAI document embeddings |
| `src/embed_spacy.py` | Generate spaCy document vectors |
| `src/embed_styledistance.py` | Generate pinned StyleDistance embeddings and provenance |
| `src/embedding_distances.py` | Convert embeddings to cosine-distance matrices |
| `R/stylo_pipeline.R` | Generate Cosine Delta distances and consensus-network outputs |
| `src/classify.py` | Compute leave-one-out 1NN accuracy and three-cluster ARI |
| `src/build_core_results.py` | Build core statistical intermediates |
| `src/build_extended_results.py` | Build kNN, silhouette, pair-type, and matrix-agreement results |
| `src/build_ieee_access_package.py` | Refresh the IEEE Access tables and figures |
| `src/validate_styledistance_extension.py` | Validate shape, alignment, finiteness, symmetry, and duplicates |
| `src/check_styledistance_reproducibility.py` | Test StyleDistance stability across batch sizes |
| `src/verify_outputs.py` | Compare regenerated Cosine Delta outputs with reference data |

## Installation

Python 3.12 was used for the stored benchmark run. These are not results from a
published journal article. The environment is only partially pinned.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r analysis/requirements.txt
python -m spacy download en_core_web_lg
```

The R analysis requires `stylo` and `networkD3`.

```r
install.packages(c("stylo", "networkD3"))
```

## Reproduce from shipped artifacts

No external API is needed for this path.

```bash
python analysis/src/classify.py
python analysis/src/validate_styledistance_extension.py
python analysis/src/build_ieee_access_package.py
```

The package builder refreshes the core and extended statistical intermediates before
writing the current publication tables and figures under `paper/ieee-access/`.

## Regenerate StyleDistance

The official SentenceTransformer model is loaded at the immutable revision recorded in
`src/config.py`.

```bash
python analysis/src/embed_styledistance.py

for s in 1 2 3 4 5; do
  python analysis/src/embedding_distances.py \
    --scenario "$s" \
    --backend styledistance \
    --source output
done

python analysis/src/validate_styledistance_extension.py
python analysis/src/check_styledistance_reproducibility.py
```

The stored StyleDistance run used:

- model: `StyleDistance/styledistance`
- revision: `b7df5f0b0480773c097ba3121d83ca32b71015ca`
- embedding dimension: 768
- pooling: the model's official SentenceTransformer mean-pooling configuration
- distance: one minus cosine similarity
- observed token range: 173 to 469 tokens
- model limit: 512 tokens

Detailed run metadata and corpus hashes are stored in
`output/styledistance_provenance.json`.

## Full regeneration

Set `OPENAI_API_KEY`, install the spaCy model, and make `Rscript` available on `PATH`.

```bash
python analysis/src/run_all.py
python analysis/src/build_ieee_access_package.py
```

Useful skip flags include `--no-openai`, `--no-spacy`, `--no-styledistance`,
`--no-stylo`, and `--no-verify`.

## Evaluation

- Local attribution: leave-one-out 1NN accuracy
- Neighborhood recovery: majority-vote kNN at k = 1, 3, 5, and 7
- Global structure: average-linkage clustering into three clusters, evaluated by ARI
- Labeled separation: silhouette coefficient
- Distance diagnostics: within-author, same-topic cross-author, and other cross-author pairs
- Representation agreement: lower-triangle Pearson matrix correlation, with 5,000 joint
  row-column permutations
- Scenario 3 inference: paired randomization tests, exact McNemar tests, and bootstrap
  confidence intervals
- Scenario 5 inference: exact binomial tests against balanced three-class chance

## Principal results

| Scenario | Cosine Delta | OpenAI | spaCy | StyleDistance |
|---|---:|---:|---:|---:|
| 1 | 1.000 | 1.000 | 1.000 | 1.000 |
| 2 | 1.000 | 1.000 | 1.000 | 0.983 |
| 3 | 0.833 | 0.917 | 0.867 | 0.883 |
| 4 | 1.000 | 1.000 | 1.000 | 1.000 |
| 5 | 0.000 | 0.000 | 0.000 | 0.000 |

Values are leave-one-out 1NN accuracy. The complete metrics, including ARI and
silhouette, are in `results/extended/tables/table3_paper_style.csv`.

## Validation status

The following statements describe the shipped June validation records, not a new
rerun performed for this archival candidate. Start with `python tools/verify_archive.py`
for a read-only integrity check. The builders above rerun statistical procedures and
overwrite outputs. They do not update the independently edited Word manuscript.

- All five StyleDistance embedding tables contain 60 aligned documents and 768 finite
  features per document.
- Distance matrices are symmetric with zero diagonals.
- Identical source texts yield cosine distances below numerical tolerance.
- Batch sizes 1, 16, and 32 produce identical 1NN and ARI values.
- Scenarios 1, 3, 4, and 5 reproduce the stored Cosine Delta tables exactly.
- Scenario 2 agrees with the stored Cosine Delta table within rounding.

See `output/styledistance_validation.json`,
`output/styledistance_batch_size_metrics.csv`, and
`output/styledistance_batch_size_distance_checks.csv`.

## Latin external check

See `../latin/README.md`. Its primary reference set retains four securely attributed
De sacramento segments and seven Responsiones ad Páleč segments. These are samples,
not independent works. The historical pipeline uses Ward.D linkage and Würzburg Delta,
the same cosine form of Delta used in the synthetic comparison, where linkage is
average. The Latin input texts are not distributed.
