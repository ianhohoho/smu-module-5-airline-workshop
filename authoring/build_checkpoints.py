from pathlib import Path
import json,shutil
root=Path(__file__).resolve().parents[1]
a=root/'authoring'
titles=['Barebones starter','First model call','Raw tool loop','Clear booking responses','Chat scaffold edit','Itinerary card','Policy retrieval','LangChain agent','Flight-status tool','MCP flight search','Changed flight inventory','Confirmed booking actions','Confirmation checks','Agents API comparison','Visual configuration lab','Traces and alerts','Failure diagnosis','Performance baseline','Performance experiment','PII guardrail','Guardrail repair','Regression suite','Handover and publishing guide']
base=['get_customer','get_booking']
raw=(a/'raw_loop.py').read_text();lang=(a/'langchain_loop.py').read_text()
manifest={}
for n,title in enumerate(titles):
    folder=root/'checkpoints'/str(n);folder.mkdir(parents=True,exist_ok=True)
    for name in ['business.py','tools.py','guardrails.py','runner.py','mcp_server.py','evaluate.py','instructions.txt']:
        shutil.copy(a/name,folder/name)
    for name in ['fixtures.json','policies.json']:shutil.copy(root/'data'/name,folder/name)
    shutil.copytree(root/'frontend',folder/'frontend',dirs_exist_ok=True)
    config={'checkpoint':n,'title':title,'engine':'starter' if n==0 else 'raw' if n<7 else 'agents_api' if n==13 else 'langchain','ui_cards':n>=5,'tool_ui':n>=2,'policy_ui':n>=6,'flight_ui':n>=8,'metrics_ui':n>=17,'evaluation_ui':n>=17,'regression_ui':n>=21,'trace':n>=15,'mask_input':n>=19,'friendly_errors':n>=16,'builder':n in [14,22]}
    if n>=21:shutil.copy(a/'regression.py',folder/'regression.py')
    if n==22:shutil.copy(a/'handover.md',folder/'handover.md')
    (folder/'config.json').write_text(json.dumps(config,indent=2)+'\n')
    allowed=base+(['search_policy'] if n>=6 else [])+(['get_flight_status'] if n>=8 else [])
    if n>=11:allowed+=['quote_flight_change','change_flight','quote_cancellation','cancel_booking','quote_seat_update','update_booking']
    if n==0:
        code='''"""Start here. Demo 1 replaces respond with a real model call."""\ndef respond(text, history, root, customer, session, emit, instructions):\n    # TODO: call the model, emit its answer and return the conversation.\n    emit({'type':'answer','text':'Starter is running. No model call yet. Follow the first live demo to connect the model.'})\n    return history\n'''
    elif n==1:
        code='''"""Demo 1: a single real model request, without tools."""\nimport os\nfrom openai import OpenAI\n\ndef respond(text, history, root, customer, session, emit, instructions):\n    client=OpenAI(timeout=60,max_retries=0)\n    messages=[*history,{'role':'user','content':text}]\n    response=client.responses.create(model=os.getenv('OPENAI_MODEL','gpt-6.2-sol'),instructions=instructions,input=messages,max_output_tokens=4096,reasoning={"effort":"low"})\n    emit({'type':'answer','text':response.output_text})\n    emit({'type':'usage','input_tokens':response.usage.input_tokens,'output_tokens':response.usage.output_tokens})\n    return messages+[{'role':'assistant','content':response.output_text}]\n'''
    elif n<7:code=raw.replace("ALLOWED = ['get_customer', 'get_booking']",'ALLOWED = '+repr(allowed))
    elif n==13:code=(a/'managed_loop.py').read_text()
    else:code=lang.replace("ALLOWED = ['get_customer', 'get_booking', 'search_policy']",'ALLOWED = '+repr(allowed)).replace('USE_MCP = False','USE_MCP = '+str(n>=9))
    (folder/'agent.py').write_text(code)
    instructions=(a/'instructions.txt').read_text()
    if n==2: instructions=instructions.replace('For missing references, ask a clear question. For unavailable records or rules, say what is missing and offer human escalation.','')
    if n>=16:instructions+='\nIf flight search fails, say the search could not be completed, do not claim a booking change, and offer a retry or human support.\n'
    if n==17:instructions+='\nEXTRA CONTEXT: '+('Historical catering notes. '*30)
    (folder/'instructions.txt').write_text('\n'.join(line.rstrip() for line in instructions.splitlines())+'\n')
    (folder/'guardrails.py').write_text((a/'guardrails.py').read_text().replace('MASK_PHONE = True','MASK_PHONE = '+str(n>=20)))
    if n==10:
        fixtures=json.loads((folder/'fixtures.json').read_text());fixtures['flights'][1]['seats']=0
        (folder/'fixtures.json').write_text(json.dumps(fixtures,indent=2)+'\n')
    if n>=19:
        toolcode=(folder/'tools.py').read_text().replace('from business import Airline','from business import Airline\nfrom guardrails import redact')
        toolcode=toolcode.replace("self.emit({'type':'tool_result','name':name,'result':result})", "result=redact(result)\n        self.emit({'type':'tool_result','name':name,'result':result})")
        (folder/'tools.py').write_text(toolcode)
    if n>=12:
        (folder/'confirmation-checks.md').write_text('# Confirmation checks\n\nRun make check.\n\n| Case | Expected saved state | Observed |\n| --- | --- | --- |\n| Decline | Friday, version 0 | Fill after testing |\n| Confirm | Sunday, version 1 | Fill after testing |\n| Repeat | Same result, version 1 | Fill after testing |\n')
    # Small visible UI change for demo 3.
    if n<4:
        css=(folder/'frontend'/'style.css').read_text().replace('.error{background:#fff0e9;border-left:3px solid #b74a22}', '.error{background:#f3f5f6}')
        (folder/'frontend'/'style.css').write_text(css)
    parent=n-1
    manifest[str(n)]={'title':title,'parent':max(0,parent),'kind':'comparison' if n in [13,14,22] else 'code','files':[]}
    (folder/'CHECKPOINT.md').write_text(f'# Checkpoint {n}: {title}\n\nEdit agent.py for orchestration; tools.py for contracts; instructions.txt for guidance.\nSupplied business.py owns the fictional records and application checks.\nRun from the repository root: `make run`.\n')
(root/'checkpoints'/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Generated 23 complete, credential-free checkpoints.')

# Keep the merged demo implementations in generated checkpoints.
import runpy
runpy.run_path(str(a/"merge_demo_parts.py"))
