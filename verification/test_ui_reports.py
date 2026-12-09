"""Read-only evidence views use explicit capability flags, including during code-along."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]

def test_evidence_views_and_codealong_flags(tmp_path,monkeypatch):
    import shutil
    from fastapi.testclient import TestClient
    shutil.copytree(ROOT/'checkpoints'/'21',tmp_path/'workspace')
    monkeypatch.setenv('WORKSHOP_ROOT',str(tmp_path))
    spec=importlib.util.spec_from_file_location('report_server',ROOT/'server.py')
    server=importlib.util.module_from_spec(spec);spec.loader.exec_module(server)
    client=TestClient(server.app)
    # Keep old checkpoint metadata while enabling the new capability.
    server.CONFIG['checkpoint']=0
    assert client.get('/health').json()['features']['trace'] is True
    assert client.get('/api/evaluations').json()==[]
    assert client.get('/api/regression').json() is None
    folder=tmp_path/'workspace'/'state'/'evaluations';folder.mkdir(parents=True)
    (folder/'first.json').write_text('[{"case":"lookup","tool_check":true}]')
    (folder/'second.json').write_text('[{"case":"lookup","tool_check":false}]')
    assert len(client.get('/api/evaluations').json())==2
    server.CONFIG['evaluation_ui']=False
    assert client.get('/api/evaluations').status_code==403
    server.CONFIG['regression_ui']=False
    assert client.get('/api/regression').status_code==403

def test_regression_saves_actual_outcomes(tmp_path):
    import shutil
    shutil.copytree(ROOT/'checkpoints'/'21',tmp_path/'workspace')
    result=subprocess.run([sys.executable,str(tmp_path/'workspace'/'regression.py')],capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    report=json.loads((tmp_path/'workspace'/'state'/'regression.json').read_text())
    assert len(report['tests'])==18
    assert all(row['result']=='pass' for row in report['tests'])
