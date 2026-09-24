# Bounded medieval Latin external check

## Scope and interpretation

Orthographia Bohemica remains the questioned text, traditionally attributed to Hus
but disputed. The analysis does not establish its true author. It illustrates
feature-count-dependent cluster attachment despite high global matrix agreement.
De sacramento is securely attributed to Hus. Its four segments belong in the primary
Hus reference set; the `exclude_de_sacramento` variant removes one Hus work only to
explore reference composition. Historical filenames are retained for traceability.

| Reference author | Sampled file-prefix groups | Samples |
|---|---|---:|
| Andrew of Brod | Andrew_Brod_Tractatus | 9 |
| Jan Hus | Hus_De_sacramento (4); Hus_Responsiones_ad_Palec (7) | 11 |
| Jacobellus of Mies | Jakoubek_De_cerimoniis | 4 |
| Nicholas of Dresden | Nicholas_Apologia (17); Nicholas_Contra_Gallum (9); Nicholas_Nisi_manducaveritis (9) | 35 |
| Peter of Pulkau | Petrus_de_Pulka_Confutatio | 6 |
| Questioned Orthographia | Ortographia_bez_prikladu_upr | 2 |

Primary: **65 reference samples + 2 questioned segments = 67**. Exploratory exclusion:
61 reference samples + 2 questioned segments = 63. Counts are segments, not counts of
independent works. The eight reference file-prefix groups do not establish a complete
bibliographic mapping to editions. The mapping from Petra's original five Hus works
to these files, and their relationship to later corpus versions, remains unresolved.
All 35 Nicholas samples are assigned to Nicholas of Dresden, not Dinkelsbühl.

## Sampling evidence, not a reconstructed historical claim

Every supplied sample has exactly 1,000 whitespace-separated words. The supplied
complete De sacramento file has 4,048. The four numbered samples, in order, exactly
match its first 4,000 words. Thus the observed rule for this work is four consecutive,
nonoverlapping, fixed-length 1,000-word chunks, with the final 48-word remainder
discarded. No padding or partial fifth chunk was used. Boundary whitespace does not
alter this token-level comparison. The sample copies supplied with the clarification
are byte-identical to those used in the analysis.

This confirms the result of sampling for De sacramento. It does not establish who
implemented the rule, when, why the tail was discarded, or that every work was sampled
by the same script. No original Latin sampling program was located. No text, remainder
or altered sample is distributed. See `metadata/sampling_audit.json` and
`metadata/input_manifest.csv` for hashes and counts only.

## Stored method and results

`analysis/run_latin_sensitivity.R` uses stylo Latin word unigrams, culling 0%, Würzburg
Delta (the cosine form of Delta used throughout the paper), and Ward.D linkage.
The Latin linkage mirrors the original stylo analysis, unlike the average linkage
used for the synthetic corpora. Stored runs cover 500, 1,000, 1,500 and 2,000 MFW for
both reference variants. The primary manuscript contrast is 1,000 versus 2,000 MFW
in `full_reference`; do not replace it with the exclusion variant.

At 1,000 MFW the questioned pair's first external branch contains seven Hus
Responsiones samples; at 2,000 it contains 14 Nicholas samples. These are dendrogram
attachments, not nearest-neighbor classifications. Stored Pearson/Spearman matrix
correlations are 0.940/0.895. Reference separation ratios are 1.058/1.044, comparable
in scale to synthetic Scenario 5 (1.12), not calibrated attribution probabilities.

`derived/` contains only eight distance matrices, seven summary CSVs and the original
R session record. Figure 8 is in `paper/ieee-access/figures/`. Numerical outputs were
copied byte-for-byte from the stored local run, not rerun for this candidate.

## Access and reproduction

Latin source texts are **not redistributed**. Neither their absence nor an author
contact implies permission to obtain or share a modern edition/transcription. Direct
access requests to corresponding author George Mikros, gmikros@hbku.edu.qa; access
depends on the corpus holders and applicable rights, and is not guaranteed.

With authorized copies of exactly the hashed samples, first verify them:

```bash
python tools/audit_latin_sampling.py --corpus-dir /private/path/samples_1000
# Optional read-only verification against an authorized complete De sacramento file:
python tools/audit_latin_sampling.py --corpus-dir /private/path/samples_1000 --complete-de-sacramento /private/path/Hus_De_sacramento.txt
```

Only after approving a rerun, in an environment matching `derived/sessionInfo.txt`:

```bash
Rscript latin/analysis/run_latin_sensitivity.R /private/path/samples_1000 /private/path/new-latin-rerun
```

The output directory must not exist. It must be outside the archive checkout and
must not contain or sit inside the input directory. The script writes raw-text copies,
wordlists and frequency tables into that private rerun directory. **Never upload it
wholesale.** Share only reviewed derived CSVs/figures, subject to permission. The
archived script changes I/O paths and safety checks only; the computation is preserved.
It has not been statistically re-executed for this release candidate.

## Context references

These are contextual references in the supplied manuscript, not evidence that a
particular edition supplied the analyzed transcription:

- K. Voleková (ed.), *Ortographia Bohemica*, Akropolis, 2019.
- B. Vykypěl, "Poznámky ke spisu Orthographia Bohemica a jeho novému vydání,"
  *Linguistica Brunensia* 68(1), 95-102, 2020. https://doi.org/10.5817/LB2020-1-8
- P. Mutlová, "Major Hussite theologians before the Compactata," in *A Companion to
  the Hussites*, 177-205, 2020. https://doi.org/10.1163/9789004414044_007

Modern edition/transcription provenance remains incomplete. The corresponding author
confirmed authorization to share the derived outputs under CC BY 4.0 on 2026-09-24.
That confirmation does not authorize redistribution of the excluded source texts.
