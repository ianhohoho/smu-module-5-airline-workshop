"""The confirmation button must inform the next agent turn of the saved result."""
import importlib.util
import json
from pathlib import Path
import shutil
from fastapi.testclient import TestClient

ROOT=Path(__file__).resolve().parents[1]


def test_confirmation_result_reaches_next_turn_without_contacts(tmp_path,monkeypatch):
    shutil.copytree(ROOT/'checkpoints/12',tmp_path/'workspace')
    monkeypatch.setenv('WORKSHOP_ROOT',str(tmp_path))
    spec=importlib.util.spec_from_file_location('confirmation_server',ROOT/'server.py')
    server=importlib.util.module_from_spec(spec);spec.loader.exec_module(server)
    seen=[]
    def fake_turn(root,message,history,customer,session,emit):
        seen.append(message);emit({'type':'answer','text':'test'});return history
    monkeypatch.setattr(server,'run_turn',fake_turn)
    with TestClient(server.app) as client:
        sid=client.post('/api/session',json={'passenger':'alex'}).json()['session']
        q=server.Airline(tmp_path/'workspace').quote('alex',sid,'ABC123','change','SQ-DEMO-21')
        approved=client.post('/api/approve',json={'session':sid,'quote_id':q['quote_id'],'accept':True})
        assert approved.status_code==200
        client.post('/api/chat',json={'session':sid,'message':'What flight am I on now?'})
        assert 'SQ-DEMO-21' in seen[-1] and '"version": 1' in seen[-1]
        assert 'alex@example.test' not in seen[-1]
        assert 'get_booking' in seen[-1]
        other=client.post('/api/session',json={'passenger':'sam'}).json()['session']
        client.post('/api/chat',json={'session':other,'message':'Hello'})
        assert seen[-1]=='Reply language: English\nHello'
