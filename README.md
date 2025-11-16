# SafeScape AI
### Digital Road Safety Co-Pilot

SafeScape AI is an intelligent hazard analysis system that helps engineers, auditors, and safety teams assess road conditions and recommend interventions based on IRC standards. The system combines natural language processing, computer vision, retrieval algorithms, ranking logic, and verification layers to produce transparent and auditable recommendations.

## FEATURES
* **Multimodal Input**
    * Accepts free-text hazard descriptions
    * Optional image/video upload with YOLO-based detection
* **Issue Normalization**
    * Converts raw descriptions into structured engineering attributes
    * Supports road type, geometry, design speed, VRU types, lighting, pavement condition, etc.
* **FAISS-Based Retrieval**
    * Fast semantic search over curated IRC clause chunks
* **Knowledge Graph Support**
    * Hazard → Intervention → Clause relationships
    * Ensures relevance and prevents hallucinated recommendations
* **Dynamic Ranking Engine**
    * Context-aware scoring based on feasibility, cost, impact, and urgency
* **LLM Recommendations**
    * Primary intervention
    * Alternatives
    * Rationale and trade-offs
    * Clause references
* **Verification Sandbox**
    * Clause ID validation
    * Rationale similarity scoring
    * Knowledge graph consistency checks
* **Streamlit UI**
    * Clean dark theme
    * Preset demo scenarios
    * Editable normalization fields
    * Clause explorer
    * JSON export

## PROJECT STRUCTURE
backend/ -> Normalizer, Retriever, Ranker, LLM, CV, KG, API streamlit_app/ -> Streamlit user interface data/ -> Documents, FAISS index, metadata kg/ -> Knowledge graph scripts/ -> Setup and build utilities

## QUICK START

1.  **Create and activate a virtual environment**

    *Windows:*
    ```cmd
    python -m venv venv
    venv\Scripts\activate
    ```
    *macOS/Linux:*
    ```sh
    python3 -m venv venv
    source venv/bin/activate
    ```

2.  **Install dependencies**
    ```sh
    pip install -r requirements.txt
    ```

3.  **Run automated setup (downloads models and builds FAISS index)**
    ```sh
    bash scripts/auto_setup_and_build.sh \
    --docs data/documents.jsonl \
    --db data/metadata.db \
    --index data/index.faiss \
    --meta data/index_meta.json
    ```
    This script will:
    * Install/update required packages
    * Download the `sentence-transformers` model (`all-mpnet-base-v2`)
    * Build the FAISS index
    * Download YOLOv8 weights
    * Produce `data/index.faiss` and `data/index_meta.json`

4.  **Start backend**
    ```sh
    uvicorn backend.main:app --reload --port 8000
    ```

5.  **Start UI**
    ```sh
    streamlit run streamlit_app/app.py
    ```

## HOW TO USE

1.  Open the Streamlit interface
2.  Choose a preset or enter a custom hazard description
3.  Optionally upload an image/video
4.  Click "Analyze"
5.  View:
    * Primary intervention
    * Alternatives
    * Verification results
    * Retrieved clauses
    * Editable normalization fields
    * Full JSON output




