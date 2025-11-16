
===================================================================





Quick start (recommended):
1. Create and activate virtualenv:
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate

2. Install Python requirements:
   pip install -r requirements.txt

3. Run the automated setup script (this will download models and build the FAISS index):
   bash scripts/auto_setup_and_build.sh --docs data/documents.jsonl --db data/metadata.db --index data/index.faiss --meta data/index_meta.json

   The script will:
     - install/upgrade pip packages if needed (sentence-transformers, faiss-cpu, ultralytics)
     - download the sentence-transformers model (all-mpnet-base-v2)
     - compute embeddings and build a FAISS index
     - download YOLOv8 weights (if ultralytics available) for CV inference
     - produce data/index.faiss and data/index_meta.json

4. Start backend:
   uvicorn backend.main:app --reload --port 8000

5. Start UI:
   streamlit run streamlit_app/app.py


