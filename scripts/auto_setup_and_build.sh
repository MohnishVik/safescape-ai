#!/usr/bin/env bash
set -e
echo "Auto setup: installing python packages and building FAISS index (may take time and download large models)."
if [ -z "$1" ]; then
  echo "Usage: bash scripts/auto_setup_and_build.sh --docs data/documents.jsonl --db data/metadata.db --index data/index.faiss --meta data/index_meta.json"
fi
# Install packages
pip install --upgrade pip
pip install -r requirements.txt
# Run python builder
python3 scripts/build_faiss_index_auto.py --docs ${DOCS:-data/documents.jsonl} --out_index ${OUT_INDEX:-data/index.faiss} --out_meta ${OUT_META:-data/index_meta.json}
echo "Auto setup complete. FAISS index at ${OUT_INDEX:-data/index.faiss} and meta at ${OUT_META:-data/index_meta.json}"
