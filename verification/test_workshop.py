import importlib.util
import os
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import pytest

ROOT=Path(__file__).resolve().parents[1]
TEST_ROOT=Path(os.getenv('TEST_WORKSPACE',str(ROOT/'checkpoints'/'21')))
sys.path.insert(0,str(TEST_ROOT))
from business import Airline
from tools import Tools,search_policy
from guardrails import redact

@pytest.fixture
def airline(tmp_path):
    shutil.copy(ROOT/'data'/'fixtures.json',tmp_path/'fixtures.json')
    return Airline(tmp_path)

def quote(a,session='s',customer='alex'):
    return a.quote(customer,session,'ABC123','change','SQ-DEMO-21')

def test_owner_can_read(airline):assert airline.get_booking('alex','ABC123')['flight']=='SQ-DEMO-11'
def test_other_owner_cannot_read(airline):
    with pytest.raises(ValueError,match='not found'):airline.get_booking('sam','ABC123')
def test_missing_reference(airline):assert 'error' in airline.get_booking('alex','')
def test_unapproved_action_blocked(airline):
    q=quote(airline)
    with pytest.raises(ValueError,match='approval'):airline.execute('alex','s',q['quote_id'])
    assert airline.get_booking('alex','ABC123')['version']==0

def test_decline_no_change(airline):
    q=quote(airline);airline.approve('alex','s',q['quote_id'],False)
    with pytest.raises(ValueError):airline.execute('alex','s',q['quote_id'])
    assert airline.get_booking('alex','ABC123')['flight']=='SQ-DEMO-11'

def test_confirm_once_and_duplicate(airline):
    q=quote(airline);airline.approve('alex','s',q['quote_id'],True)
    first=airline.execute('alex','s',q['quote_id']);second=airline.execute('alex','s',q['quote_id'])
    assert first==second
    assert airline.get_booking('alex','ABC123')['version']==1
    assert airline.status('SQ-DEMO-21')['seats']==1

def test_approval_bound_to_session(airline):
    q=quote(airline)
    with pytest.raises(ValueError):airline.approve('alex','other',q['quote_id'],True)

def test_expired_quote(airline):
    q=quote(airline)
    with airline.connect() as db:
        q['expires']=0;db.execute('UPDATE quotes SET body=? WHERE id=?',(json.dumps(q),q['quote_id']))
    airline.approve('alex','s',q['quote_id'],True)
    with pytest.raises(ValueError,match='expired'):airline.execute('alex','s',q['quote_id'])

def test_seats_rechecked(airline):
    q=quote(airline)
    with airline.connect() as db:
        flights=airline.read(db,'_flights');flights[1]['seats']=0;airline.save(db,'_flights',flights)
    airline.approve('alex','s',q['quote_id'],True)
    with pytest.raises(ValueError,match='full'):airline.execute('alex','s',q['quote_id'])

def test_stale_booking(airline):
    q=quote(airline)
    other=airline.quote('alex','s','ABC123','update','18B')
    airline.approve('alex','s',other['quote_id'],True);airline.execute('alex','s',other['quote_id'])
    airline.approve('alex','s',q['quote_id'],True)
    with pytest.raises(ValueError,match='changed'):airline.execute('alex','s',q['quote_id'])

def test_cancel_refund(airline):
    q=airline.quote('alex','s','ABC123','cancel');assert q['refund']==450
    airline.approve('alex','s',q['quote_id'],True);airline.execute('alex','s',q['quote_id'])
    assert airline.get_booking('alex','ABC123')['status']=='cancelled'

def test_tool_allowlist_and_argument_identity(airline):
    tools=Tools(airline.root,'alex','s',lambda e:None,['get_booking'])
    assert 'error' in tools.call('cancel_booking',{'quote_id':'fake'})
    assert 'error' in tools.call('get_booking',{'reference':'XYZ999','customer':'sam'})

def test_masking():
    assert 'alex@example.test' not in redact('alex@example.test +65 9123 4567')
    if json.loads((TEST_ROOT/'config.json').read_text())['checkpoint']>=20:
        assert '9123' not in redact('alex@example.test +65 9123 4567')
    assert 'S1234567A' in redact('S1234567A')  # documented limitation, not comprehensive detector

def test_policy_retrieval():
    result=search_policy(ROOT/'data','Flex date change fee')
    assert result['sources'][0]['id']=='fare-flex'

def test_all_checkpoint_syntax_and_manifest():
    manifest=json.loads((ROOT/'checkpoints'/'manifest.json').read_text())
    assert list(manifest)==list(map(str,range(23)))
    for n in manifest:
        for file in (ROOT/'checkpoints'/n).rglob('*.py'):
            compile(file.read_text(),str(file),'exec')
        config=json.loads((ROOT/'checkpoints'/n/'config.json').read_text())
        assert config['checkpoint']==int(n)

def test_catch_up_preserves_work(tmp_path):
    spec=importlib.util.spec_from_file_location('launcher',ROOT/'workshop.py');launcher=importlib.util.module_from_spec(spec);spec.loader.exec_module(launcher)
    shutil.copytree(ROOT/'checkpoints',tmp_path/'checkpoints',ignore=shutil.ignore_patterns('__pycache__'))
    launcher.ROOT=tmp_path;launcher.WORK=tmp_path/'workspace';launcher.RUNTIME=tmp_path/'.runtime'
    launcher.catch_up(0,True)
    (launcher.WORK/'my-attempt.txt').write_text('keep me')
    (tmp_path/'.env').write_text('THIS_IS_NOT_A_REAL_SECRET=keep')
    launcher.catch_up(5,True)
    assert list((tmp_path/'backups').glob('*/my-attempt.txt'))[0].read_text()=='keep me'
    assert (tmp_path/'.env').read_text()=='THIS_IS_NOT_A_REAL_SECRET=keep'
    assert json.loads((launcher.WORK/'config.json').read_text())['checkpoint']==5
    with pytest.raises(SystemExit):launcher.catch_up(999,True)
    assert json.loads((launcher.WORK/'config.json').read_text())['checkpoint']==5


def test_finish_advances_once_and_preserves_edits(tmp_path,monkeypatch):
    spec=importlib.util.spec_from_file_location('finish_launcher',ROOT/'workshop.py');launcher=importlib.util.module_from_spec(spec);spec.loader.exec_module(launcher)
    shutil.copytree(ROOT/'checkpoints',tmp_path/'checkpoints',ignore=shutil.ignore_patterns('__pycache__'))
    launcher.ROOT=tmp_path;launcher.WORK=tmp_path/'workspace';launcher.RUNTIME=tmp_path/'.runtime'
    launcher.catch_up(0,True)
    (launcher.WORK/'attempt.txt').write_text('saved attempt')
    restarted=[]
    monkeypatch.setattr(launcher,'run',lambda no_browser:restarted.append(no_browser))
    monkeypatch.setattr(sys,'argv',['workshop.py','finish','1','--yes','--no-browser'])
    launcher.main()
    assert json.loads((launcher.WORK/'config.json').read_text())['checkpoint']==1
    assert list((tmp_path/'backups').glob('*/attempt.txt'))[0].read_text()=='saved attempt'
    (launcher.WORK/'after-finish.txt').write_text('keep my edits')
    launcher.main()
    assert (launcher.WORK/'after-finish.txt').read_text()=='keep my edits'
    assert restarted==[True,True]
    monkeypatch.setattr(sys,'argv',['workshop.py','finish','3','--yes'])
    with pytest.raises(SystemExit):launcher.main()
    assert len(restarted)==2
