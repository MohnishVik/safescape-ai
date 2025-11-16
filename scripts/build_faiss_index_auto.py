#!/usr/bin/env python3
import argparse, json, os, sys
parser = argparse.ArgumentParser()
parser.add_argument('--docs', required=True)
parser.add_argument('--out_index', required=True)
parser.add_argument('--out_meta', required=True)
args = parser.parse_args()

print('Loading documents from', args.docs)
docs = []
with open(args.docs, 'r', encoding='utf-8') as f:
    for line in f:
        docs.append(json.loads(line))
texts = [d['text'] for d in docs]
try:
    from sentence_transformers import SentenceTransformer
    import numpy as np, faiss
except Exception as e:
    print('Required libraries not installed:', e)
    sys.exit(1)
print('Downloading/Loading sentence-transformers model (all-mpnet-base-v2) ...')
model = SentenceTransformer('all-mpnet-base-v2')
print('Computing embeddings...')
embs = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
# normalize and build Index
import numpy as np
embs = np.asarray(embs).astype('float32')
faiss.normalize_L2(embs)
d = embs.shape[1]
index = faiss.IndexFlatIP(d)
print('Adding vectors to FAISS index...')
index.add(embs)
faiss.write_index(index, args.out_index)
print('Writing meta mapping...')
meta = [{'clause_id':d['clause_id'],'doc_id':d['doc_id'],'source':d['source'],'title':d['title']} for d in docs]
with open(args.out_meta,'w',encoding='utf-8') as f: json.dump(meta,f,indent=2)
print('FAISS index and meta written to', args.out_index, args.out_meta)
