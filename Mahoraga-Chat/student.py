"""Independent sparse multiclass perceptron. Changes only on explicit labels."""
import re,sqlite3,json,math,hashlib
MODES=('chat','research','code')
def features(s):
    terms=re.findall(r'[a-z0-9_]+',s.lower())[:100]
    return {hashlib.sha256(t.encode()).hexdigest()[:20] for t in terms+[' '.join(x) for x in zip(terms,terms[1:])]}
def predict(w,x):
    scores=[sum(w.get(k,[0]*3)[i] for k in x) for i in range(3)]
    return MODES[max(range(3),key=scores.__getitem__)],scores
def update(w,x,target):
    i=MODES.index(target)
    label,s=predict(w,x)
    j=max((a for a in range(3) if a!=i),key=s.__getitem__)
    if s[i]-s[j]<2:
        for k in x:
            row=w.setdefault(k,[0]*3)
            row[i]+=1
            row[j]-=1
def route(db,prompt='',action='',label=''):
    if len(prompt)>3000:raise ValueError()
    x=features(prompt)
    with sqlite3.connect(db) as c:
        c.execute('CREATE TABLE IF NOT EXISTS lessons(id INTEGER PRIMARY KEY,features TEXT,label TEXT)')
        c.execute('BEGIN IMMEDIATE')
        if action=='train':
            if label not in MODES or not x:raise ValueError()
            c.execute('INSERT INTO lessons(features,label) VALUES(?,?)',(json.dumps(sorted(x)),label))
        elif action=='undo':c.execute('DELETE FROM lessons WHERE id=(SELECT max(id) FROM lessons)')
        elif action=='reset':c.execute('DELETE FROM lessons')
        rows=c.execute('SELECT features,label FROM lessons ORDER BY id').fetchall()
        weights={}
        for keys,target in rows:update(weights,json.loads(keys),target)
        mode,scores=predict(weights,x)
        return dict(mode=mode,scores=scores,lessons=len(rows),weights=len(weights)*3)
