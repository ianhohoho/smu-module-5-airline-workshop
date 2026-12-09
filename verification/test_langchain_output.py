"""Replay the reported content blocks and tool events without API calls."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
import importlib.util
import json
import shutil
import sys
import pytest
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, ToolMessage
ROOT=Path(__file__).resolve().parents[1]
class ScriptedModel(FakeMessagesListChatModel):
    root_async_client: object = None
    def bind_tools(self, tools, **kwargs): return self
@pytest.fixture
def demo(tmp_path,monkeypatch):
    source=ROOT/'checkpoints/8'
    for f in ['fixtures.json','policies.json']:shutil.copy(source/f,tmp_path/f)
    monkeypatch.syspath_prepend(str(source))
    for name in ['tools','business','guardrails']:monkeypatch.delitem(sys.modules,name,raising=False)
    spec=importlib.util.spec_from_file_location('demo5_under_test',source/'agent.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module,tmp_path

def test_structured_clarification_is_text_without_fake_tool_events(demo):
    module,root=demo;events=[]
    answer='What’s your departure airport or booking reference?'
    model=ScriptedModel(responses=[AIMessage(content=[{'type':'text','text':answer,'annotations':[],'id':'msg_demo','phase':'final_answer'}])],root_async_client=SimpleNamespace(close=AsyncMock()))
    with patch.object(module,'ChatOpenAI',return_value=model):
        module.respond('Is there a lounge at the departure airport?',[],root,'alex','test',events.append,'Ask for missing booking details.')
    assert [e['text'] for e in events if e['type']=='answer']==[answer]
    assert not [e for e in events if e['type'].startswith('tool_')]
    model.root_async_client.close.assert_awaited_once()

def test_booking_followup_keeps_context_and_emits_tool_events(demo):
    module,root=demo;events=[]
    def call(name,args,id):return AIMessage(content='',tool_calls=[{'name':name,'args':args,'id':id,'type':'tool_call'}])
    replies=[call('get_booking',{'reference':'ABC123'},'booking-1'),AIMessage(content='Your flight departs from SIN.'),call('get_airport_services',{'airport_code':'SIN'},'airport-1'),AIMessage(content=[{'type':'reasoning','summary':[]},{'type':'text','text':'SIN has the fictional East Lounge.','phase':'final_answer'}])]
    model=ScriptedModel(responses=replies,root_async_client=SimpleNamespace(close=AsyncMock()))
    with patch.object(module,'ChatOpenAI',return_value=model):
        history=module.respond('Show my booking ABC123.',[],root,'alex','test',events.append,'Use tools.')
        history=module.respond('Is there a lounge at the departure airport?',history,root,'alex','test',events.append,'Use tools.')
    assert [(e['name'],e['type']) for e in events if e['type'].startswith('tool_')]==[('get_booking','tool_start'),('get_booking','tool_result'),('get_airport_services','tool_start'),('get_airport_services','tool_result')]
    result=next(e['result'] for e in events if e.get('name')=='get_airport_services' and e['type']=='tool_result')
    assert result['lounge']=='East Lounge'
    assert [e['text'] for e in events if e['type']=='answer']==['Your flight departs from SIN.','SIN has the fictional East Lounge.']
    assert len([m for m in history if isinstance(m,ToolMessage)])==2
