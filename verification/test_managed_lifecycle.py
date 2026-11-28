"""Offline regressions for two failures found by replaying Demo 8."""
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import httpx
import pytest
from openai import ConflictError, NotFoundError

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from managed_cleanup import cleanup_sessions


def api_error(cls,status):
    return cls('test response',response=httpx.Response(status,request=httpx.Request('DELETE','https://example.test/test')),body=None)


def test_cleanup_cancels_only_recorded_busy_session_and_retries():
    attempts=[];cancelled=[]
    def delete(sid):
        attempts.append(sid)
        if sid=='busy' and attempts.count(sid)<3:raise api_error(ConflictError,409)
        if sid=='gone':raise api_error(NotFoundError,404)
    sessions=SimpleNamespace(delete=delete,events=SimpleNamespace(create=lambda sid,events:cancelled.append((sid,events))))
    client=SimpleNamespace(beta=SimpleNamespace(agents=SimpleNamespace(sessions=sessions)))
    remaining=cleanup_sessions(client,['busy','gone'],pause=lambda _:None)
    assert remaining==[]
    assert cancelled==[('busy',[{'type':'agent.session.input.cancel'}])]
    assert attempts==['busy','busy','busy','gone']


def test_cleanup_retains_unsettled_session_for_retry():
    def delete(sid):raise api_error(ConflictError,409)
    sessions=SimpleNamespace(delete=delete,events=SimpleNamespace(create=lambda *a,**k:None))
    client=SimpleNamespace(beta=SimpleNamespace(agents=SimpleNamespace(sessions=sessions)))
    assert cleanup_sessions(client,['busy'],report=lambda _:None,pause=lambda _:None)==['busy']


def test_managed_result_is_json_text_and_failed_turn_is_recorded(tmp_path,monkeypatch):
    sys.path.insert(0,str(ROOT/'checkpoints/12'))
    spec=importlib.util.spec_from_file_location('managed_test',ROOT/'authoring/managed_loop.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    class Stream:
        def with_result_collection(self):return self
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def __iter__(self):yield SimpleNamespace(type='agent.session.created',session=SimpleNamespace(id='test-session'))
        def get_final_result(self):raise RuntimeError('simulated failure after creation')
    def create(**kwargs):
        result=kwargs['tool_handlers']['search_flights']({'day':'Sunday'})
        assert isinstance(result,str)
        assert json.loads(result)==[{'id':'SQ-DEMO-21'}]
        return Stream()
    fake=SimpleNamespace(beta=SimpleNamespace(agents=SimpleNamespace(sessions=SimpleNamespace(create=create))))
    monkeypatch.setattr(module,'OpenAI',lambda **kw:fake)
    monkeypatch.setattr(module,'Tools',lambda *args:SimpleNamespace(call=lambda *args:[{'id':'SQ-DEMO-21'}]))
    with pytest.raises(RuntimeError,match='simulated failure'):
        module.respond('Find Sunday flights',[],tmp_path,'alex','local-session',lambda _:None,'test instructions')
    assert json.loads((tmp_path/'state/managed_sessions.json').read_text())==['test-session']
