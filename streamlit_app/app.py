# streamlit_app/app.py
import streamlit as st
import requests
import json
import os
import io
import time
import sys
import traceback
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import Wedge
from requests.exceptions import ReadTimeout, RequestException

# ----------------------------
# Setup folders & page config
# ----------------------------
os.makedirs("uploads", exist_ok=True)
os.makedirs("streamlit_app/assets", exist_ok=True)

st.set_page_config(
    page_title="SafeScape AI — Digital Road Safety Co-Pilot",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ----------------------------
# Theme / branding
# ----------------------------
BG = "#0b1221"
ACCENT = "#ff6a00"
SAFE = "#10b981"
CAUTION = "#f59e0b"
TEXT = "#e6eef8"

logo_path_png = "streamlit_app/assets/logo.png"
logo_path_svg = "streamlit_app/assets/logo.svg"
app_title = "SafeScape AI"
app_tagline = "Digital Road Safety Co-Pilot"

# ----------------------------
# Header (Fix A: st.image + columns)
# ----------------------------
col_logo, col_title, col_time = st.columns([0.14, 1.0, 0.3])

with col_logo:
    if os.path.exists(logo_path_png):
        try:
            # preferred new API
            st.image(logo_path_png, width=72)
        except Exception:
            # fallback for older streamlit versions
            st.image(logo_path_png, width=72)
    elif os.path.exists(logo_path_svg):
        try:
            st.image(logo_path_svg, width=72)
        except Exception:
            st.markdown(f"<div style='width:72px;height:72px;background:{ACCENT};border-radius:8px'></div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div style='width:72px;height:72px;background:{ACCENT};border-radius:8px'></div>", unsafe_allow_html=True)

with col_title:
    st.markdown(f"<div style='color:{TEXT};font-size:26px;font-weight:700;margin-bottom:0'>{app_title}</div>", unsafe_allow_html=True)
    st.markdown(f"<div style='color:#9fb0c8;margin-top:-6px'>{app_tagline}</div>", unsafe_allow_html=True)

with col_time:
    st.markdown(f"<div style='text-align:right;color:{TEXT};font-size:12px'>Hackathon Demo • {time.strftime('%Y-%m-%d %H:%M:%S')}</div>", unsafe_allow_html=True)

st.markdown("---")

# ----------------------------
# Layout: Presets | Input | Controls
# ----------------------------
col1, col2, col3 = st.columns([1.2, 2.4, 1.6])

with col1:
    st.markdown("### Preset Scenarios")
    presets = {
        "Rural Curve Night Crashes": "Sharp curve on a rural road with no lighting. Faded edge markings and frequent crashes. Vehicles overshoot during rain.",
        "Urban School Crossing": "Urban school zone with high pedestrian movement, no zebra crossing, and vehicles speeding during peak hours.",
        "Shoulder Erosion (Highway)": "National highway segment with shoulder erosion and no guardrail. High-speed vehicles at 80 kmph. Recent run-off-road crash."
    }
    for name, text in presets.items():
        if st.button(name):
            st.session_state['input_text'] = text
            st.session_state['auto_run'] = True
        st.write("")

with col2:
    st.markdown("### Describe the Hazard (Custom Input)")
    input_text = st.text_area("Free text description (location, geometry, casualties, traffic):", value=st.session_state.get('input_text', ''), height=150)
    uploaded = st.file_uploader("Upload site image or short video (optional)", type=['jpg', 'jpeg', 'png', 'mp4'])
    c1, c2 = st.columns([1, 1])
    with c1:
        analyze_pressed = st.button("Analyze Hazard & Recommend 🚀")
    with c2:
        st.checkbox("Auto-run when preset loaded", value=True, key="auto_toggle")

    if uploaded:
        upload_path = os.path.join("uploads", uploaded.name)
        with open(upload_path, "wb") as f:
            f.write(uploaded.getbuffer())

        # Use the latest Streamlit image API: width='stretch' preferred, fallback numeric
        try:
            st.image(upload_path, caption="Uploaded preview", width='stretch')
        except Exception:
            try:
                st.image(upload_path, caption="Uploaded preview", width=600)
            except Exception:
                st.write(f"Uploaded file saved: {upload_path}")

with col3:
    st.markdown("### Demo Controls")
    st.markdown("- Use Presets for quick demos")
    st.markdown("- Upload images named `pothole.jpg`, `faded_marking.png` to trigger hints")
    if st.button("Run Sample (Sharp Curve)"):
        st.session_state['input_text'] = presets["Rural Curve Night Crashes"]
        st.session_state['auto_run'] = True
    st.markdown("---")
    st.markdown("### Export / Last Output")
    if st.button("Download Latest JSON"):
        if st.session_state.get('last_output'):
            st.download_button("Download JSON", json.dumps(st.session_state['last_output'], indent=2), file_name="recommendation.json")

st.markdown("---")

# ----------------------------
# Robust pipeline runner
# ----------------------------
def run_pipeline(text, image_hint=None):
    """
    Try HTTP backend first (longer timeout). If that fails, try local backend modules.
    If both fail, return a safe offline stub so UI never crashes.
    """
    payload = {'text': text, 'image_hint': image_hint}

    # 1) Try HTTP backend
    try:
        r = requests.post("http://localhost:8000/api/v1/recommend", json=payload, timeout=30)
        r.raise_for_status()
        out = r.json()
        out["_source"] = "backend_http"
        return out
    except ReadTimeout:
        st.warning("Backend HTTP request timed out (30s). Falling back to local modules or offline demo.")
    except RequestException as e:
        st.warning(f"Backend HTTP request failed: {e}. Falling back to local modules or offline demo.")
    except Exception as e:
        st.warning(f"Unexpected error calling backend HTTP: {e}. Falling back to local modules or offline demo.")

    # 2) Try local backend modules
    try:
        project_root = os.path.abspath(os.getcwd())
        if project_root not in sys.path:
            sys.path.insert(0, project_root)

        # Importing backend package and expected modules
        from backend import normalizer, retriever, kg, ranker, llm_wrapper, verifier  # type: ignore

        norm = normalizer.normalize_issue(text, image_hint)
        kg_hints = kg.get_hints(norm)
        retrieved = retriever.retrieve(text, topk=8, hints=kg_hints)
        candidates = ranker.generate_candidates(retrieved, kg_hints, norm)
        out = llm_wrapper.generate_recommendation({
            "normalized": norm,
            "retrieved": retrieved,
            "candidates": candidates,
            "kg_hints": kg_hints
        })
        verification = verifier.verify_output(out, retrieved)
        out["normalized"] = norm
        out["retrieved"] = retrieved
        out["kg_hints"] = kg_hints
        out["verification"] = verification
        out["_source"] = "backend_local"
        return out

    except ModuleNotFoundError:
        st.warning("Local `backend` package not found. Ensure `backend/` exists and contains __init__.py if you want local fallback.")
    except Exception:
        st.warning("Error while running local backend modules — see console for traceback. Using offline stub.")
        traceback.print_exc()

    # 3) Offline stub response (safe defaults)
    stub_out = {
        "primary_intervention": "Offline demo: no backend available",
        "confidence": 0.45,
        "rationale": "Offline demo result. Start backend (uvicorn) to get live recommendations.",
        "alternatives": [],
        "retrieved": [],
        "normalized": {
            "road_type": "rural",
            "geometry": "straight",
            "design_speed_kmph": 50,
            "crashes_last_year": 0,
            "vru_types": [],
            "shoulder_width_m": 0.0,
            "pavement_condition": "fair",
            "lighting": "yes"
        },
        "verification": {
            "clause_ids_exist": False,
            "rationale_similarity_score": 0.0,
            "kg_compatibility": False
        },
        "_source": "offline_stub"
    }
    return stub_out

# ----------------------------
# Trigger pipeline (auto or button)
# ----------------------------
if (st.session_state.get("auto_run") and st.session_state.get("input_text")) or ( 'analyze_pressed' in locals() and analyze_pressed ):
    st.session_state["auto_run"] = False
    text = st.session_state.get("input_text") or input_text
    image_hint = None

    if uploaded:
        hazards = []
        name = uploaded.name.lower()
        if "pothole" in name:
            hazards.append("pothole")
        if "fade" in name or "mark" in name:
            hazards.append("faded_marking")
        image_hint = {"hazards": hazards, "confidence": 0.8}

    with st.spinner("Running pipeline — normalizing, retrieving, ranking..."):
        out = run_pipeline(text, image_hint)

    st.session_state["last_output"] = out

# ----------------------------
# Render output
# ----------------------------
out = st.session_state.get("last_output")
if not out:
    st.info("Run a preset or provide a custom input and click Analyze 🚀 to produce a recommendation.")
    st.stop()

primary = out.get("primary_intervention", "No intervention suggested")
confidence = float(out.get("confidence", 0.0)) * 100

cols = st.columns([2.4, 1, 1])

with cols[0]:
    st.markdown(f"""
    <div style="background:#ffffff06;padding:18px;border-radius:10px;border-left:6px solid {ACCENT}">
        <h3 style="color:{TEXT};margin:0;font-weight:700">PRIMARY INTERVENTION</h3>
        <h2 style="color:{ACCENT};margin:6px 0 0 0;font-size:26px">{primary}</h2>
        <div style="color:#9fb0c8;margin-top:8px">{out.get('rationale','')}</div>
    </div>
    """, unsafe_allow_html=True)

with cols[1]:
    fig, ax = plt.subplots(figsize=(2.2, 2.2))
    ax.axis("equal")
    ang = max(0, min(360, confidence * 3.6))
    ax.add_patch(Wedge((0, 0), 1, 0, ang, width=0.32, facecolor=ACCENT))
    ax.add_patch(Wedge((0, 0), 1, ang, 360, width=0.32, facecolor="#111827"))
    ax.text(0, 0, f"{int(confidence)}%", ha="center", va="center", fontsize=14, color=TEXT)
    ax.set_xticks([]); ax.set_yticks([])
    st.pyplot(fig, bbox_inches="tight", transparent=True)

with cols[2]:
    ver = out.get("verification", {}) or {}
    st.markdown("#### Audit & Verification")
    st.markdown(f"- Clause IDs Valid: {'✅' if ver.get('clause_ids_exist') else '❌'}")
    st.markdown(f"- Rationale Similarity: {ver.get('rationale_similarity_score', 0.0):.3f}")
    st.markdown(f"- KG Consistency: {'✅' if ver.get('kg_compatibility') else '❌'}")
    if ver.get("rationale_similarity_score", 0.0) < 0.68:
        st.warning("Rationale similarity below threshold — verifier flagged potential mismatch.")

st.markdown("---")

# ----------------------------
# Engine Room — Normalizer (editable)
# ----------------------------
with st.expander("Engine Room — Normalizer (Review & Edit)"):
    norm = out.get("normalized", {}) or {}

    # coerce defaults for possibly-None fields
    rt = norm.get("road_type") or "rural"
    geom = norm.get("geometry") or "straight"
    pav = norm.get("pavement_condition") or "fair"
    vru_list = norm.get("vru_types") or []

    a, b = st.columns(2)
    with a:
        road_type = st.selectbox("Road type", ["rural", "urban", "highway"], index=["rural","urban","highway"].index(rt))
        geometry = st.selectbox("Geometry", ["straight", "curve", "junction"], index=["straight","curve","junction"].index(geom))
        design_speed = st.number_input("Design speed (kmph)", value=int(norm.get("design_speed_kmph") or 0))
        crashes_last_year = st.number_input("Crashes last year", value=int(norm.get("crashes_last_year") or 0))
    with b:
        vru_types = st.text_input("VRU types (comma-separated)", value=",".join(vru_list))
        shoulder_width = st.number_input("Shoulder width (m)", value=float(norm.get("shoulder_width_m") or 0.0))
        pavement = st.selectbox("Pavement condition", ["good", "fair", "poor"], index={"good":0,"fair":1,"poor":2}[pav])
        lighting = st.selectbox("Lighting present", ["yes", "no"], index=0 if (norm.get("lighting") or "yes") == "yes" else 1)

    if st.button("Re-run pipeline with edited normalization"):
        from backend import retriever, kg as kgmod, ranker, llm_wrapper, verifier  # type: ignore

        norm_edit = dict(norm)
        norm_edit.update({
            "road_type": road_type,
            "geometry": geometry,
            "design_speed_kmph": design_speed,
            "crashes_last_year": crashes_last_year,
            "vru_types": [x.strip() for x in vru_types.split(",") if x.strip()],
            "shoulder_width_m": shoulder_width,
            "pavement_condition": pavement,
            "lighting": lighting,
        })

        kg_hints = kgmod.get_hints(norm_edit)
        retrieved = retriever.retrieve(st.session_state.get("input_text", ""), topk=8, hints=kg_hints)
        candidates = ranker.generate_candidates(retrieved, kg_hints, norm_edit)
        out_new = llm_wrapper.generate_recommendation({
            "normalized": norm_edit,
            "retrieved": retrieved,
            "candidates": candidates,
            "kg_hints": kg_hints
        })
        verification = verifier.verify_output(out_new, retrieved)

        out_new["normalized"] = norm_edit
        out_new["retrieved"] = retrieved
        out_new["kg_hints"] = kg_hints
        out_new["verification"] = verification

        st.session_state["last_output"] = out_new
        st.experimental_rerun()

# ----------------------------
# Knowledge Base — Top Clauses
# ----------------------------
st.markdown("### Knowledge Base — Top Clauses")
for r in out.get("retrieved", [])[:8]:
    doc = r.get("doc", {}) or {}
    cid = doc.get("clause_id", "n/a")
    score = r.get("score", 0.0)
    st.markdown(f"""
    <div style="border-radius:8px;padding:10px;margin-bottom:10px;background:#0f172a;">
      <div style="display:flex;align-items:center;">
        <div style="font-weight:700;color:{TEXT};flex:1">{doc.get('title','Clause')}</div>
        <div style="color:#9fb0c8;margin-left:8px">ID: <span style="color:{ACCENT}">{cid}</span></div>
        <div style="margin-left:12px;color:#9fb0c8">score: {score:.2f}</div>
      </div>
      <div style="color:#bcd1e6;margin-top:8px">{doc.get('text','')[:300]}...</div>
      <div style="margin-top:8px">
        <span style="background:#082033;color:#9fb0c8;padding:6px;border-radius:6px;margin-right:6px">Impact: {doc.get('impact')}</span>
        <span style="background:#082033;color:#9fb0c8;padding:6px;border-radius:6px;margin-right:6px">Cost: {doc.get('cost_flag')}</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ----------------------------
# Knowledge Graph visualization
# ----------------------------
with st.expander("Knowledge Graph (visual)"):
    try:
        data = json.load(open("kg/graph.json", "r", encoding="utf-8"))
        G = nx.DiGraph()
        for n in data.get("nodes", []):
            G.add_node(n["id"])
        for e in data.get("edges", []):
            G.add_edge(e["source"], e["target"])
        plt.figure(figsize=(6, 3))
        pos = nx.spring_layout(G, seed=3)
        nx.draw(G, pos, with_labels=True, node_color="#0b1221", edge_color=ACCENT, font_color=TEXT, node_size=700)
        st.pyplot(plt.gcf())
    except Exception as e:
        st.write("KG visualization not available:", e)

st.markdown("---")

# ----------------------------
# Alternatives
# ----------------------------
st.markdown("### Alternatives")
alts = out.get("alternatives", []) or []
if alts:
    alt_cols = st.columns(len(alts))
    for i, a in enumerate(alts):
        with alt_cols[i]:
            st.markdown(
                f"<div style='padding:10px;border-radius:8px;background:#071426'><h4 style='color:{TEXT}'>{a.get('intervention')}</h4><div style='color:#9fb0c8'>{a.get('notes')}</div></div>",
                unsafe_allow_html=True
            )
else:
    st.write("No alternatives returned.")

st.markdown("---")

# ----------------------------
# Raw JSON
# ----------------------------
with st.expander("Full Output JSON"):
    st.json(out)
