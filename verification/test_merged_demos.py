"""Offline checks for the main demos' newly integrated capabilities."""
import importlib.util,json,shutil,sys,types
from pathlib import Path
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[1]

def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def test_readiness_language_and_meal_endpoint(tmp_path,monkeypatch):
 shutil.copytree(ROOT/'checkpoints/22',tmp_path/'workspace')
 monkeypatch.setenv('WORKSHOP_ROOT',str(tmp_path));monkeypatch.delenv('OPENAI_API_KEY',raising=False)
 srv=load('merged_server',ROOT/'server.py');seen=[]
 def fake(root,message,history,customer,session,emit):seen.append(message);return history
 srv.run_turn=fake
 with TestClient(srv.app) as c:
  assert c.get('/api/readiness').json()=={'key_configured':False,'doctor':{'status':'Not run'},'regression':{'status':'Not run'}}
  sid=c.post('/api/session',json={'passenger':'alex'}).json()['session']
  assert c.post('/api/chat',json={'session':sid,'message':'Hi','language':'bad'}).status_code==400
  assert not srv.sessions[sid]['busy']
  a=srv.Airline(tmp_path/'workspace');before=a.get_booking('alex','ABC123')
  q=a.quote('alex',sid,'ABC123','meal','vegetarian')
  r=c.post('/api/approve',json={'session':sid,'quote_id':q['quote_id'],'accept':True})
  assert r.status_code==200,r.text
  assert r.json()['request_id']
  assert a.get_booking('alex','ABC123')==before
  c.post('/api/chat',json={'session':sid,'message':'What did you save?','language':'Mandarin'})
  assert 'Reply language: Mandarin' in seen[-1]
  assert 'request_id' in seen[-1]

@pytest.mark.parametrize('elapsed,alerts',[(1.999,0),(2.001,1)])
def test_slow_alert_uses_tool_duration(tmp_path,monkeypatch,elapsed,alerts):
 shutil.copytree(ROOT/'checkpoints/15',tmp_path/'workspace');root=tmp_path/'workspace'
 m=load('slow_runner',root/'runner.py')
 def respond(text,history,root,customer,session,emit,instructions):
  emit({'type':'tool_start','name':'get_booking'});emit({'type':'tool_result','name':'get_booking','result':{'seat':'18A'}});return history
 monkeypatch.setitem(sys.modules,'agent',types.SimpleNamespace(respond=respond))
 with patch.object(m.time,'perf_counter',side_effect=[0,elapsed]):m.run_turn(root,'Hi',[],'alex','s',lambda e:None)
 p=root/'state/alerts.jsonl';rows=p.read_text().splitlines() if p.exists() else []
 assert len(rows)==alerts
 if rows:
  alert=json.loads(rows[0]);trace=json.loads((root/'state/traces.jsonl').read_text());assert alert['run_id']==trace['run_id']

@pytest.mark.parametrize('start,end',[(1,3),(3,5),(6,8),(8,10),(10,12)])
def test_merged_finish_keeps_backup(tmp_path,monkeypatch,start,end):
 launcher=load('merged_launcher',ROOT/'workshop.py');launcher.ROOT=tmp_path;launcher.WORK=tmp_path/'workspace';launcher.RUNTIME=tmp_path/'.runtime'
 for n in [start,end]:shutil.copytree(ROOT/'checkpoints'/str(n),tmp_path/'checkpoints'/str(n))
 shutil.copy(ROOT/'checkpoints/manifest.json',tmp_path/'checkpoints/manifest.json')
 launcher.catch_up(start,True);(launcher.WORK/'attempt.txt').write_text('my edit')
 monkeypatch.setattr(launcher,'run',lambda no_browser:None);monkeypatch.setattr(sys,'argv',['workshop.py','finish',str(end),'--yes','--no-browser'])
 launcher.main();assert json.loads((launcher.WORK/'config.json').read_text())['checkpoint']==end
 assert len(list((tmp_path/'backups').glob('*/attempt.txt')))==1
