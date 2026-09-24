# Rights and provenance review

Reviewed 2026-09-24. This is a release-preparation record, not a legal opinion.

## Authorization

The public repository carries an MIT code license and CC BY 4.0 data license. On
2026-09-24 George Mikros confirmed that all authors authorize these licenses for
included code, research data and figures, including the Latin-derived outputs, and
that no corpus-provider agreement restricts sharing those derived outputs. This
confirmation is not an independently inspected provider contract.

| Material | Treatment | Evidence / qualification |
|---|---|---|
| Project-authored code and scripts | MIT | Existing LICENSE and corresponding-author confirmation |
| Synthetic corpora, cached vectors, tables, figures, documentation | CC BY 4.0 | LICENSE-DATA and corresponding-author confirmation |
| Latin matrices, summary tables, input hashes, Figure 8 | CC BY 4.0 | Explicit corresponding-author confirmation, 2026-09-24 |
| Latin texts, copied corpus folders, wordlists/frequency tables | Excluded | Nonredistribution policy; edition provenance unresolved |
| Manuscript, portraits, journal template, correspondence | Excluded | Outside this research-materials deposit |
| Third-party model weights, training datasets, packages | Not bundled | Obtain separately under their own terms |

Licenses apply by file scope, not as alternatives for every file. `LICENSE` and
`LICENSE-DATA` govern those scopes. Zenodo supports multiple licenses for mixed uploads:
https://help.zenodo.org/docs/deposit/describe-records/licenses/

## Third-party checks

- The StyleDistance model card at the pinned revision declares MIT. Its weights and
  training corpora are not included or relicensed by this archive.
  https://huggingface.co/StyleDistance/styledistance/blob/b7df5f0b0480773c097ba3121d83ca32b71015ca/README.md
- The official spaCy en_core_web_lg model card declares MIT. Only derived document
  vectors are included, not the model or its training corpora.
  https://huggingface.co/spacy/en_core_web_lg
- The current OpenAI Services Agreement allocates output rights to the customer,
  subject to applicable law, and leaves responsibility for input rights/output use
  with the customer. This does not prove the historical account's applicable terms
  or create rights in third-party text. The authors' confirmation supports this
  deposit's inclusion of synthetic texts and cached vectors. No keys are included.
  https://openai.com/policies/services-agreement/
- R/Python packages are dependencies, not redistributed package bundles. Their own
  licenses govern installations; a requirements file does not relicense them.

Primary sources checked 2026-09-24. A medieval work's age does not establish rights
to redistribute a modern edition or transcription. Those texts remain excluded.

## Content safeguards

Only selected Latin numerical CSVs, the session record, metadata and figures enter
the deposit. Latin reruns create working text copies under `corpus_*` and vocabulary
and frequency files. Never upload a complete rerun output directory. The private
review folder includes manuscript extracts and portraits and must not be deposited.
