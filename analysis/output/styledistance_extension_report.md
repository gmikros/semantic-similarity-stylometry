# StyleDistance Extension Validation Report

## Scope

One independent content-independent style baseline was added without changing the corpus, labels, distance metric, or evaluation protocol.

## Implementation

- Model: `StyleDistance/styledistance`
- Pinned revision: `b7df5f0b0480773c097ba3121d83ca32b71015ca`
- Official SentenceTransformer mean-pooling implementation, 768 dimensions, cosine distance.
- All 300 documents fit the 512-token model limit. Observed maximum: 469 tokens.
- Software: sentence-transformers 2.7.0, transformers 4.40.1, PyTorch 2.3.1+cu121, NumPy 1.26.4.

## Main Results

- Scenario 3: StyleDistance 1NN = 0.883, ARI = 0.532, silhouette = 0.285. It ranks second on 1NN and ARI, behind OpenAI and ahead of spaCy and Cosine Delta.
- Scenario 2: StyleDistance retains high local accuracy (0.983) but average-linkage ARI collapses to 0.001, showing that local neighbor quality does not guarantee balanced global clusters.
- Scenario 5: StyleDistance fails at 1NN (0.000) and does not recover with larger neighborhoods (k=5: 0.100; k=7: 0.117).
- In Scenario 5, mean same-topic cross-author StyleDistance is 0.000132, compared with mean within-author distance 0.007234. The representation is therefore organized around the constructed topic twins in this stress test.

## Validation

- All five embedding tables contain 60 aligned document ids, 768 finite values per document, nonzero vectors, symmetric cosine-distance matrices, and zero diagonals.
- Identical source texts agree to a maximum cosine-distance tolerance below 1e-10.
- Batch-size checks at 1, 16, and 32 produce identical 1NN and ARI results in every scenario. Pairwise-distance correlations are effectively 1.0.
- The unexpected Scenario 2 ARI was reproduced and traced to average-linkage clusters of sizes 58, 1, and 1, not to label misalignment or numerical instability.

## Assessment

The extension is validated with an important caveat. StyleDistance is independent of the text-generation provider and directly targets content-independent style, yet it still fails under the benchmark's strongest topic confound. The Scenario 2 local-global divergence also shows why local attribution and global clustering must be reported separately.

## Traceability

- Embeddings and distance matrices: `analysis/output/Sc*_StyleDistance_embeddings.csv` and `analysis/output/Sc*_styledistance_embedding_distance_*.csv`
- Model and token provenance: `analysis/output/styledistance_provenance.json`
- Validation: `analysis/output/styledistance_validation.json`
- Batch-size stability: `analysis/output/styledistance_batch_size_metrics.csv` and `analysis/output/styledistance_batch_size_distance_checks.csv`
- Updated tables: `paper/ieee-access/tables/`
- Updated figures: `paper/ieee-access/figures/`
