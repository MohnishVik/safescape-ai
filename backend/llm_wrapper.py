def generate_recommendation(context):
    norm=context['normalized']; retrieved=context['retrieved']; candidates=context.get('candidates',[])
    primary=candidates[0]['intervention'] if candidates else 'improve_signage'
    human_map={'guardrail':'Install W-beam guardrail with chevrons and raised pavement markers','chevron_signs':'Install chevron signs and raised reflective pavement markers','raised_markers':'Install raised reflective pavement markers','speed_management':'Reduce speed limit and add calming measures','zebra_crossing':'Install raised zebra crossing and school zone signage','shoulder_reconstruction':'Reconstruct shoulder and improve drainage'}
    primary_text=human_map.get(primary, primary.replace('_',' ').title())
    clause_ids=[]; rationale_parts=[]
    for r in retrieved:
        txt=r['doc'].get('text','').lower()
        for key in ['guardrail','chevron','mark','zebra','shoulder','pothole','speed']:
            if key in txt:
                clause_ids.append(r['doc'].get('clause_id', r['doc'].get('id', 'unknown')))
                rationale_parts.append(r['doc'].get('text','')[:180]); break
    if not clause_ids and retrieved:
        clause_ids=[retrieved[0]['doc'].get('clause_id', 'unknown')]; rationale_parts=[retrieved[0]['doc'].get('text','')[:180]]
    out={'primary_intervention':primary_text,'primary_clause_ids':clause_ids,'primary_intervention_type':primary,'rationale':' '.join(rationale_parts),'tradeoffs':{'pros':['Reduces crash severity'],'cons':['Costly']},'alternatives':[],'confidence':0.82}
    for c in candidates[1:3]:
        out['alternatives'].append({'intervention':c['intervention'],'clause_ids':clause_ids[:1],'intervention_type':c['intervention'],'notes':c.get('reason','')})
    return out
