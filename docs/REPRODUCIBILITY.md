# Reproducibility levels and environment

## What was verified for the archival snapshot

File counts, SHA-256, stored-table/manuscript comparisons, package-content checks
and script syntax/safety tests. No embeddings, distances, clustering, statistical
tests or synthetic corpora were regenerated. The Word manuscript was not edited.
Old manuscript-building scripts are excluded.

The snapshot was published as version 2.1.0-rc1 at
https://doi.org/10.5281/zenodo.22939679. GitHub subsequently received citation and
status updates. Its manifest covers its current files; the separate Zenodo manifest
covers the fixed deposit. See `../ARCHIVE_STATUS.md` for the published ZIP checksum.

## Workflows

1. **Inspect and verify.** `python tools/verify_archive.py` requires standard-library
   Python only. It checks hashes, sizes and unexpected files. Integrity verification
   does not independently establish the correctness of a research result.
2. **Recompute synthetic results from cached representations.** In a separate copy,
   install `analysis/requirements.txt` and follow `analysis/README.md`. This needs no
   API key or R, but overwrites outputs and was not run during archival preparation. These
   requirements also include full-generation dependencies, not only analysis packages.
3. **Regenerate representations / Latin check.** Full synthetic regeneration uses a
   paid OpenAI API, external model downloads and R. `run_all.py` re-chunks Scenarios
   1/2 unless `--no-chunk` is supplied. The Latin check requires authorized copies of
   the restricted inputs matching the archived hashes. Without them only derived
   results can be inspected, not reproduced end to end. See `latin/README.md`.

## Historical environment evidence

- `analysis/output/styledistance_provenance.json`: Python 3.12.5, PyTorch 2.3.1+cu121,
  transformers 4.40.1, sentence-transformers 2.7.0, RTX 4090 CUDA execution, immutable
  model revision, corpus hashes and token counts.
- `analysis/output/styledistance_extension_report.md`: also records NumPy 1.26.4.
  These are historical records, not new validation runs.
- `latin/derived/sessionInfo.txt`: R 4.3.1, stylo 0.7.5, dendextend 1.19.1 and the
  remaining loaded package versions for the stored Latin run.
- The requirements files are installation constraints, not a complete historical
  lockfile/container. Exact historical spaCy model/package, pandas, SciPy,
  scikit-learn and all transitive versions are not fully locked. A fresh installation
  must not be described as byte-identical reproduction without testing.
- OpenAI `text-embedding-3-small` is a hosted model name, not an immutable downloadable
  checkpoint. The exact document vectors used by the study are included.

## Settings from source

Synthetic clustering uses average linkage and three clusters. Bootstrap: 20,000
resamples, seed 7. Paired randomization: 50,000 permutations, seed 11. Matrix
agreement: 5,000 joint row/column permutations, seed 17. McNemar contrasts are paired.
Scenario 5 tests use exact binomial probabilities against 1/3 chance; the two p
columns in its display rows repeat one test, not two independent tests. CI is not
applicable to those rows. Raw p-values are unadjusted. CSV scientific notation and
manuscript multiplication/superscript notation express the same numerical values.

The primary Latin set retains De sacramento. Its exclusion checks reference
composition, not authenticity. Orthographia has no ground-truth author label here.
StyleDistance training includes same-content/different-style contrasts; this benchmark
does not identify a causal training mechanism. Matrix disagreement alone is not
evidence of complementary authorship information.

## Presentation sources and provenance

Figure filenames predate manuscript numbering. Use `RESULTS_CROSSWALK.csv` to map
them. Figures 1, 2 and 5 are supplied presentation assets. Figure 1's drawing function
was found inside an excluded manuscript builder. Exact final-style renderers for
Figures 2/5 were not located; their data and related diagnostic plots are included.
Do not claim the package builder regenerates every publication asset.

Sample-level Latin identity is recorded by hashes. Mapping to Petra's original five
Hus works, later corpus versions, editions and transcription/normalization history
remains unresolved. The De sacramento audit confirms the observed 4,000+48 sampling
rule for one supplied file; it is not an original sampling log.

`Data/` holds reference artifacts; `analysis/output/` supplies current builder inputs.
`Corpus/Scenario 3_identical_control` is a legacy control, not a sixth experimental
condition. Never substitute it for `Corpus/Scenario 3`.
