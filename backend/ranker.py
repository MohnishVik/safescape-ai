def generate_candidates(retrieved, kg_hints, normalized):
    candidates=[]
    for it in kg_hints.get('expected_intervention_types',[]):
        score=0.6 + (0.2 if normalized.get('crashes_last_year',0)>=3 else 0.0)
        candidates.append({'intervention':it,'score':score,'reason':'kg_hint'})
    for r in retrieved:
        for t in r['doc'].get('tags',[]):
            it=t + '_intervention'
            if not any(c['intervention']==it for c in candidates):
                candidates.append({'intervention':it,'score':0.25,'reason':'retrieved_tag'})
    candidates=sorted(candidates, key=lambda x:x['score'], reverse=True)
    return candidates
