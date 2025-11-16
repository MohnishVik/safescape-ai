from backend.kg_loader import get_graph

def get_hints(normalized):
    """
    Use the loaded Knowledge Graph to suggest hazards and expected intervention types
    based on the normalized issue and optional image hints.
    """
    G = get_graph()
    hints = {
        "expected_intervention_types": [],
        "hazards": []
    }

    # 1) Hazards from road geometry
    geom = (normalized.get("geometry") or "").lower()
    if geom == "curve":
        hints["hazards"].append("sharp_curve")
    elif geom == "straight":
        # no specific hazard from geometry
        pass

    # 2) Hazards from image / CV hints
    image_hints = normalized.get("image_hints") or {}
    if isinstance(image_hints, dict) and "hazards" in image_hints:
        for h in image_hints["hazards"]:
            if h:
                hints["hazards"].append(h)

    # Deduplicate hazards
    hints["hazards"] = list(dict.fromkeys(hints["hazards"]))

    # 3) From hazards → interventions using KG edges
    expected = []
    seen = set()
    for h in hints["hazards"]:
        if G.has_node(h):
            for nbr in G.successors(h):
                if nbr not in seen:
                    seen.add(nbr)
                    expected.append(nbr)

    hints["expected_intervention_types"] = expected
    return hints
