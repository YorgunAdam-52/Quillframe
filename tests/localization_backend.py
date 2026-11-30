"""Persistent application-level language setting regression."""
import sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import server
with tempfile.TemporaryDirectory() as d:
    server.init(d); cid=server.cid()
    assert server.local_api('GET','/api/app/language',{}, {})['language']=='tr'
    server.local_api('POST','/api/app/language',{}, {'language':'en'})
    server.DB.close();server.init(d)
    assert server.local_api('GET','/api/app/language',{}, {})['language']=='en'
    assert server.cid()==cid
    try:
        server.local_api('POST','/api/app/language',{}, {'language':'de'})
        raise AssertionError('invalid language accepted')
    except ValueError:pass
    server.DB.close();print('PASS persistent language and validation')
