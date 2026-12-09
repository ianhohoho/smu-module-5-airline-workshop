"""Evaluation evidence survives a second run and uses honest labels."""
import importlib.util
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'checkpoints'/'21'))

def test_eval_preserves_both_reports(tmp_path,monkeypatch):
    spec=importlib.util.spec_from_file_location('rehearsal_evaluate',ROOT/'authoring'/'evaluate.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    (tmp_path/'instructions.txt').write_text('Fictional policy instructions')
    monkeypatch.setattr('builtins.input',lambda prompt:'y')
    def fake_run(root,prompt,history,customer,session,emit):
        emit({'type':'tool_start','name':'get_booking'})
        emit({'type':'answer','text':'Test response'})
        emit({'type':'metrics','input_tokens':10,'output_tokens':2,'duration_s':0.1})
    monkeypatch.setattr(module,'run_turn',fake_run)
    module.evaluate(tmp_path)
    first=next((tmp_path/'state'/'evaluations').glob('*.json'))
    before=first.read_bytes()
    module.evaluate(tmp_path)
    files=list((tmp_path/'state'/'evaluations').glob('*.json'))
    assert len(files)==2
    assert first.read_bytes()==before
    assert len(json.loads((tmp_path/'state'/'evaluation.json').read_text()))==5


def test_langchain_closes_async_client_on_success_and_error(tmp_path,monkeypatch):
    import asyncio
    from types import SimpleNamespace
    from langchain_core.messages import AIMessage
    spec=importlib.util.spec_from_file_location('rehearsal_langchain',ROOT/'authoring'/'langchain_loop.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    import shutil
    shutil.copy(ROOT/'data'/'fixtures.json',tmp_path/'fixtures.json')
    closed=[]
    class Client:
        async def close(self):closed.append(True)
    monkeypatch.setattr(module,'ChatOpenAI',lambda **kwargs:SimpleNamespace(root_async_client=Client()))
    class Agent:
        async def ainvoke(self,*args,**kwargs):return {'messages':[AIMessage(content='Ready')]}
    monkeypatch.setattr(module,'create_agent',lambda **kwargs:Agent())
    module.respond('test',[],tmp_path,'alex','s',lambda event:None,'test')
    assert closed==[True]
    class FailingAgent:
        async def ainvoke(self,*args,**kwargs):raise RuntimeError('Simulated model failure')
    monkeypatch.setattr(module,'create_agent',lambda **kwargs:FailingAgent())
    import pytest
    with pytest.raises(RuntimeError,match='Simulated model failure'):
        module.respond('test',[],tmp_path,'alex','s',lambda event:None,'test')
    assert closed==[True,True]
