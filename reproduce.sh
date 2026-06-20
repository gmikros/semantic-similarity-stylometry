#!/usr/bin/env bash
# Reproduction driver for macOS/Linux.
# The default path uses shipped artifacts and does not require an API key, R, or a GPU.
# Pass --full to regenerate embeddings and Cosine Delta outputs from the corpora.
set -euo pipefail
cd "$(dirname "$0")"

PY="${PYTHON:-python}"

if [ ! -d ".venv" ]; then
  "$PY" -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate

pip install -r analysis/requirements.txt

if [ "${1:-}" = "--full" ]; then
  shift
  python -m spacy download en_core_web_lg
  python analysis/src/run_all.py "$@"
else
  python analysis/src/classify.py
  python analysis/src/validate_styledistance_extension.py
fi

python analysis/src/build_ieee_access_package.py

echo "Done. See paper/ieee-access and analysis/output."
