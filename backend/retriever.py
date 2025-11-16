import os, json
# Retriever supports FAISS if data/index.faiss exists; otherwise uses TF-IDF fallback
if os.path.exists('data/index.faiss') and os.path.exists('data/index_meta.json'):
    use_faiss = True
else:
    use_faiss = False
if not use_faiss:
    # TF-IDF fallback
    DATA_FILE = os.path.join('data','index_data.json')
    _index_data=None; _vect=None; _X=None
    def _load_index():
        global _index_data,_vect,_X
        if _index_data is None:
            with open(DATA_FILE,'r',encoding='utf-8') as f: _index_data=json.load(f)
            feature_names=_index_data['feature_names']
            from sklearn.feature_extraction.text import TfidfVectorizer
            _vect = TfidfVectorizer(vocabulary={w:i for i,w in enumerate(feature_names)})
            texts=[d['text'] for d in _index_data['docs']]; _X=_vect.fit_transform(texts)
    from sklearn.metrics.pairwise import cosine_similarity
    def retrieve(query, topk=8, hints=None):
        _load_index()
        q = query
        if hints and 'hazards' in hints and hints['hazards']:
            q = q + ' ' + ' '.join(hints['hazards'])
        qv = _vect.transform([q]); sims = cosine_similarity(qv, _X)[0]
        idxs = sims.argsort()[::-1][:topk]; docs=_index_data['docs']; results=[]
        for i in idxs:
            results.append({'score':float(sims[i]), 'doc':docs[i]})
        return results
else:
    # FAISS retrieval (requires scripts/build_faiss_index_auto.py to have run)
    import faiss, numpy as np
    meta = json.load(open('data/index_meta.json','r',encoding='utf-8'))
    index = faiss.read_index('data/index.faiss')
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer('all-mpnet-base-v2')
    def retrieve(query, topk=8, hints=None):
        q = query
        if hints and 'hazards' in hints and hints['hazards']:
            q = q + ' ' + ' '.join(hints['hazards'])
        q_emb = model.encode([q], convert_to_numpy=True)
        import numpy as np
        faiss.normalize_L2(q_emb)
        D,I = index.search(q_emb, topk)
        results = []
        for idx,dist in zip(I[0], D[0]):
            m = meta[idx]
            # load doc from data/documents.jsonl by clause_id (simple approach)
            results.append({'score':float(dist),'doc':m})
        return results
