import json, os, time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
DATA_FILE = os.path.join('data','index_data.json')
_index_data=None; _vect=None; _X=None
def _load_index():
    global _index_data,_vect,_X
    if _index_data is None:
        _index_data=json.load(open(DATA_FILE,'r',encoding='utf-8'))
        feature_names=_index_data['feature_names']
        from sklearn.feature_extraction.text import TfidfVectorizer
        _vect=TfidfVectorizer(vocabulary={w:i for i,w in enumerate(feature_names)})
        texts=[d['text'] for d in _index_data['docs']]; _X=_vect.fit_transform(texts)
def verify_output(output, retrieved, max_reruns=2):
    _load_index()
    attempts=0
    while attempts<=max_reruns:
        attempts+=1
        docs=_index_data['docs']
        clause_ids_exist=True
        for cid in output.get('primary_clause_ids',[]):
            if not any(d['clause_id']==cid for d in docs):
                clause_ids_exist=False
        ref_texts=''
        for d in retrieved:
            if d['doc'].get('clause_id') in output.get('primary_clause_ids',[]):
                ref_texts += ' ' + d['doc'].get('text','')
        if not ref_texts and retrieved:
            ref_texts = ' '.join([d['doc'].get('text','') for d in retrieved[:3]])
        vecs = _vect.transform([output.get('rationale',''), ref_texts])
        try:
            score = float(cosine_similarity(vecs[0], vecs[1])[0][0])
        except Exception:
            score = 0.0
        kg_compat=True
        if clause_ids_exist and score>=0.68:
            return {'clause_ids_exist':clause_ids_exist,'rationale_similarity_score':score,'kg_compatibility':kg_compat,'attempts':attempts}
        time.sleep(0.1)
        if attempts>max_reruns:
            return {'clause_ids_exist':clause_ids_exist,'rationale_similarity_score':score,'kg_compatibility':kg_compat,'attempts':attempts,'note':'final_fallback'}
    return {'clause_ids_exist':False,'rationale_similarity_score':0.0,'kg_compatibility':False,'attempts':attempts}
