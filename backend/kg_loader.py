import json, networkx as nx, os
G = nx.DiGraph()
def load_graph(path='kg/graph.json'):
    global G
    G = nx.DiGraph()
    if not os.path.exists(path):
        return
    data = json.load(open(path,'r',encoding='utf-8'))
    for n in data.get('nodes',[]): G.add_node(n['id'], **{k:v for k,v in n.items() if k!='id'})
    for e in data.get('edges',[]): G.add_edge(e['source'], e['target'], **{k:v for k,v in e.items() if k not in ('source','target')})
def get_graph(): return G
