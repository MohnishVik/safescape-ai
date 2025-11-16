import os, json
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
from backend import normalizer, retriever, kg_loader, kg, ranker, llm_wrapper, verifier
app = FastAPI(title='RoadSafeGPT Final API (v2)')
class RecommendRequest(BaseModel):
    text: str
    image_hint: Optional[dict] = None
@app.on_event('startup')
def startup():
    kg_loader.load_graph('kg/graph.json')
@app.post('/api/v1/recommend')
def recommend(req: RecommendRequest):
    norm = normalizer.normalize_issue(req.text, req.image_hint)
    kg_hints = kg.get_hints(norm)
    retrieved = retriever.retrieve(req.text, topk=8, hints=kg_hints)
    candidates = ranker.generate_candidates(retrieved, kg_hints, norm)
    output = llm_wrapper.generate_recommendation({'normalized':norm,'retrieved':retrieved,'candidates':candidates,'kg_hints':kg_hints})
    verification = verifier.verify_output(output, retrieved)
    output['normalized'] = norm; output['retrieved'] = retrieved; output['kg_hints'] = kg_hints; output['verification'] = verification
    return output
