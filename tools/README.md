# tools/

Helper scripts that sit outside the core reproducible pipeline in `analysis/`.

## Corpus generation (runnable)

| Script | Purpose | Requirements |
|--------|---------|--------------|
| `generate_blocks_llm.py` | Generate fresh author-voice and shared topic blocks with an LLM, following `docs/prompt_templates.md`. | `OPENAI_API_KEY`; `openai` package (in `analysis/requirements.txt`). |

Workflow:

```bash
python tools/generate_blocks_llm.py --intra 0.5 --inter 0.5 --length 300 \
       --n-topics 20 --out blocks/scenario_new
python analysis/src/generate_scenario.py --intra 0.5 --inter 0.5 --length 300 \
       --blocks-dir blocks/scenario_new --out "Corpus/Scenario new"
```

This is path-clean and portable; output is non-deterministic unless the model/params make
it so.

To reproduce the study's results and publication assets, use the pipeline in `analysis/`
and `analysis/src/build_ieee_access_package.py`.
