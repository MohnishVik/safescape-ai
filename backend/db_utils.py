import sqlite3, json
def get_clause_by_id(clause_id, db_path='data/metadata.db'):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('SELECT doc_id, source, clause_id, title, text, tags, applicability, impact, cost_flag FROM documents WHERE clause_id=?', (clause_id,))
    row = c.fetchone()
    conn.close()
    if not row: return None
    return {'doc_id':row[0],'source':row[1],'clause_id':row[2],'title':row[3],'text':row[4],'tags': json.loads(row[5]),'applicability': json.loads(row[6]),'impact':row[7],'cost_flag':row[8]}
