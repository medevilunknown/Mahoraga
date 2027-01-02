import tempfile,app,student,json,threading,urllib.request as u
from pathlib import Path
from unittest.mock import patch
train={'chat':['hello tell me a joke','explain a concept','help me plan a holiday','how are you today'],
'research':['look into horizon kv','check for evidence on caching','research new models','find papers about computer vision'],
'code':['fix my python function','write a javascript program','debug this error','refactor the code']}
test={'chat':['hello again','tell me a story','how are penguins adapted','plan a meal','explain why leaves fall','what is a function'],
'research':['look into memory compression','research SSD wear','find papers about quantization','check for evidence on reinforcement learning','investigate new programming languages','compare recent studies on python'],
'code':['fix my swift program','debug a crash','refactor this module','write a python parser','implement a stack','look into a bug in my function']}
def run():
 with tempfile.TemporaryDirectory() as td:
    db=app.DB=Path(td)/'tmp.db'
    def score():
        cases=[(s,t,student.route(db,s)['mode']) for t,items in test.items() for s in items]
        print('correct',sum(t==p for s,t,p in cases),'of',len(cases))
        for s,t,p in cases:
            if t!=p:print('miss',s,t,'->',p)
    score()
    for i in range(4):
        for target in train:student.route(db,train[target][i],'train',target)
    score()
    a=student.route(db,'check for evidence')
    student.route(db,'gather resources','train','research')
    student.route(db,action='undo')
    assert student.route(db,'check for evidence')==a
    assert student.route(db,action='reset')['weights']==0
    print('undo/reset passed')
    srv=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
    app.HOST='127.0.0.1:'+str(srv.server_port)
    base='http://'+app.HOST
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    def post(url,**d):
        req=u.Request(base+'/'+url,json.dumps(d).encode(),{'X-Session':app.TOKEN,'Origin':base})
        return json.load(u.urlopen(req))
    assert app.TOKEN in u.urlopen(base).read().decode()
    try:u.urlopen(base+'/chat',b'{}');raise AssertionError()
    except u.HTTPError as e:assert e.code==403
    with patch.object(app,'fetch',return_value={'message':{'content':'research'}}):
        s='look into quantum computing'
        r=post('teacher',prompt=s)
        assert post('student',prompt=s)['lessons']==0
        assert post('student',prompt=s,action='train',label=r['label'])['mode']=='research'
    assert post('student',prompt='look into trees')['mode']=='research'
    with patch.object(app,'research',return_value=([['sample','https://example.org','source']],[])) as web,patch.object(app,'fetch',return_value={'message':{'content':'Example [1] [[NOTE]] sample note'}}):
        r=post('chat',prompt='private question',search='public')
        web.assert_called_once_with('public')
        assert r['candidate']=='sample note' and not post('notes')
        key=post('notes',action='save',topic='public',note=r['candidate'])[0][0]
        assert post('chat',prompt='public')['used']==['public']
        assert not post('notes',action='delete',key=key)
        assert not post('chat',prompt='public')['used']
        assert web.call_count==1
    print('HTTP session, simulated teacher, search isolation, note approval, recall and removal passed')
    srv.shutdown();srv.server_close()
if __name__=='__main__':run()
