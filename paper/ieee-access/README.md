# IEEE Access manuscript package

This directory contains the current publication figures and tables.

## Contents

- `figures/`: seven manuscript figures in PNG and, where available, PDF format
- `tables/`: machine-readable versions of Tables I-V

Figure-file mapping:

| Manuscript figure | File |
|---|---|
| Figure 1 | `Fig1_ieee_benchmark_workflow.png` |
| Figure 2 | `Fig1_design_separation.*` |
| Figure 3 | `Fig2_performance_heatmaps.*` |
| Figure 4 | `Fig3_within_between_distributions.*` |
| Figure 5 | `Fig5_pairtype_decomposition.*` |
| Figure 6 | `Fig4_knn_recovery.*` |
| Figure 7 | `Fig6_mantel_agreement.*` |

The filename stems reflect the historical analysis sequence and are retained to preserve
traceability from the generated manuscript.

The tables cover corpus design, Cosine Delta separation, representation performance,
inferential statistics for Scenarios 3 and 5, and correlations among representation
distance matrices.

Regenerate the statistical intermediates and current paper assets with:

```bash
python analysis/src/build_ieee_access_package.py
```
