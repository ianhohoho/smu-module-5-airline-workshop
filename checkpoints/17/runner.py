"""Supplied transport/observability wrapper. The agent loop lives in agent.py."""
import json
import os
import time
import uuid
from pathlib import Path
from guardrails import redact


def run_turn(root, text, history, customer, session, emit):
    import agent
    root=Path(root)
    config=json.loads((root/'config.json').read_text())
    instructions=(root/'instructions.txt').read_text()
    if (root/'builder.json').exists():
        custom=json.loads((root/'builder.json').read_text())
        instructions+='\nAdditional tone guidance: '+custom.get('instructions','')[:2000]
    model_text=redact(text) if config.get('mask_input') else text
    record={'run_id':uuid.uuid4().hex[:12],'started':time.time(),'events':[],'input':redact(model_text),'checkpoint':config['checkpoint']}
    tool_started={}
    def event(item):
        item=dict(item)
        if item.get('type')=='tool_start':
            tool_started[item['name']]=time.perf_counter()
            if config.get('slow_tool_alerts') and (root/'state'/'slow-tool.flag').exists():time.sleep(2.5)
        if item.get('type')=='tool_result' and item.get('name') in tool_started:
            item['duration_ms']=round((time.perf_counter()-tool_started.pop(item['name']))*1000,1)
        safe=redact(item)
        record['events'].append(safe)
        emit(safe)
    try:
        from langsmith import tracing_context
        enabled=config.get('trace') and os.getenv('LANGSMITH_TRACING','false').lower()=='true'
        with tracing_context(enabled=bool(enabled)):
            result=agent.respond(model_text,history,root,customer,session,event,instructions)
        record['status']='completed'
        return result
    except Exception as error:
        record['status']='failed'
        # Avoid logging provider headers or credentials through arbitrary repr(error).
        if isinstance(error,(ValueError,RuntimeError,TimeoutError)):
            detail=redact(str(error))[:600]
        else: detail=f'{type(error).__name__}: check API access, service connectivity or the edited code.'
        event({'type':'error','text':('I could not finish this request. No success is confirmed. ' if config.get('friendly_errors') else '')+detail})
        return history
    finally:
        record['duration_s']=round(time.time()-record['started'],3)
        usage=[e for e in record['events'] if e['type']=='usage']
        record['input_tokens']=sum(e.get('input_tokens',0) for e in usage)
        record['output_tokens']=sum(e.get('output_tokens',0) for e in usage)
        rates=[os.getenv(k,'') for k in ['INPUT_USD_PER_MILLION','OUTPUT_USD_PER_MILLION']]
        record['estimated_usd']=None
        if all(rates):
            try:record['estimated_usd']=(record['input_tokens']*float(rates[0])+record['output_tokens']*float(rates[1]))/1e6
            except ValueError:pass
        state=root/'state';state.mkdir(exist_ok=True)
        if config.get('trace'):
            with (state/'traces.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
            failed=record['status']=='failed' or any(('error' in str(e.get('result','')).lower() or e.get('failed',False)) for e in record['events'] if e['type']=='tool_result')
            if failed:
                with (state/'alerts.jsonl').open('a') as f:f.write(json.dumps({'run_id':record['run_id'],'message':'Review failed model/tool step','owner':'Workshop support','trace':'/api/traces/'+record['run_id']})+'\n')
        if config.get('trace') and config.get('slow_tool_alerts'):
            for item in record['events']:
                if item.get('type')=='tool_result' and item.get('duration_ms',0)>2000:
                    with (state/'alerts.jsonl').open('a') as f:
                        f.write(json.dumps({'run_id':record['run_id'],'tool':item['name'],'duration_ms':item['duration_ms'],'message':'Slow tool: '+item['name'],'owner':'Workshop support','trace':'/api/traces/'+record['run_id']})+'\n')
        event({'type':'metrics','run_id':record['run_id'],'duration_s':record['duration_s'],'input_tokens':record['input_tokens'],'output_tokens':record['output_tokens'],'estimated_usd':record['estimated_usd']})


def chat_cli(root):
    history=[]; session=uuid.uuid4().hex
    print('Fictional airline / live API. Type quit to end. Approval uses the web UI.')
    while True:
        text=input('You: ').strip()
        if text.lower() in ['quit','exit']:break
        def show(item):
            if item['type']=='answer':print('Assistant:',item['text'])
            else:print(json.dumps(item))
        history=run_turn(root,text,history,'alex',session,show)
