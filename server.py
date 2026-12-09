"""Supplied local web transport. No production authentication or public hosting."""
import asyncio
import importlib
import json
import os
import re
from pathlib import Path
import secrets
import sys
import traceback
from fastapi import FastAPI,Request,HTTPException
from fastapi.responses import FileResponse,JSONResponse,StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field

ROOT=Path(os.environ.get('WORKSHOP_ROOT',Path(__file__).parent))
WORK=ROOT/'workspace'
sys.path.insert(0,str(WORK))
TOKEN=os.environ.get('WORKSHOP_TOKEN',secrets.token_urlsafe(20))
CONFIG=json.loads((WORK/'config.json').read_text())
load_error=None
try:
    import agent
    from business import Airline
    from runner import run_turn
except Exception as e:
    load_error=f'{type(e).__name__}: {e}'
    traceback.print_exc()

app=FastAPI(docs_url=None,redoc_url=None)
sessions={}

def codespace_origin():
    """Trust only the current Codespace URL derived from process configuration."""
    if os.environ.get('CODESPACES')!='true':return None
    name=os.environ.get('CODESPACE_NAME','')
    domain=os.environ.get('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN','')
    port=os.environ.get('WORKSHOP_PORT','8765')
    label=r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?'
    if not re.fullmatch(label,name):return None
    if not re.fullmatch(r'[0-9]{1,5}',port) or not 1<=int(port)<=65535:return None
    host_label=f'{name}-{port}'
    if not re.fullmatch(label,host_label):return None
    labels=domain.split('.')
    if len(labels)<2 or len(domain)>253 or not all(re.fullmatch(label,x) for x in labels):return None
    return f'https://{host_label}.{domain}'

def allowed_write_origin(origin,base_url):
    if not origin or origin.rstrip('/')==base_url.rstrip('/'):return True
    forwarded_origin=codespace_origin()
    if not forwarded_origin:return False
    if origin==forwarded_origin:return True
    # Codespaces rewrites Origin and Host to localhost but retains HTTPS in
    # the ASGI scheme. Permit only that observed pair on the configured port.
    port=os.environ.get('WORKSHOP_PORT','8765')
    return origin==f'http://localhost:{port}' and base_url.rstrip('/')==f'https://localhost:{port}'

@app.middleware('http')
async def local_only(request,call_next):
    if request.method in ['POST','PUT','DELETE']:
        origin=request.headers.get('origin')
        if not allowed_write_origin(origin,str(request.base_url)):
            return JSONResponse({'detail':'Cross-origin writes are not allowed.'},status_code=403)
    response=await call_next(request)
    response.headers['Cache-Control']='no-store'
    response.headers['X-Content-Type-Options']='nosniff'
    return response

@app.get('/health')
def health():return {'instance':TOKEN,'checkpoint':CONFIG['checkpoint'],'title':CONFIG['title'],'load_error':load_error,'configured':bool(os.getenv('OPENAI_API_KEY')),'ui_cards':CONFIG.get('ui_cards',False),'builder':CONFIG.get('builder',False),'features':{k:CONFIG.get(k,False) for k in ['tool_ui','policy_ui','flight_ui','trace','metrics_ui','evaluation_ui','regression_ui','language_ui','evidence_ui','managed_session_ui','style_presets','readiness_ui']}}

@app.get('/')
def page():return FileResponse(WORK/'frontend'/'index.html')
app.mount('/assets',StaticFiles(directory=WORK/'frontend'),name='assets')

class SessionInput(BaseModel):
    passenger:str='alex'

@app.post('/api/session')
def new_session(body:SessionInput):
    if body.passenger not in ['alex','sam']:raise HTTPException(400,'Unknown fictional passenger')
    key=secrets.token_urlsafe(24)
    sessions[key]={'customer':body.passenger,'history':[],'busy':False,'application_result':None}
    return {'session':key,'passenger':body.passenger}

def session(key):
    if key not in sessions:raise HTTPException(401,'Start a new demo session after restarting the app.')
    if load_error:raise HTTPException(503,load_error)
    return sessions[key]

class Chat(BaseModel):
    session:str
    message:str=Field(min_length=1,max_length=4000)
    language:str='English'

@app.post('/api/chat')
async def chat(body:Chat):
    ctx=session(body.session)
    if ctx['busy']:raise HTTPException(409,'Wait for the current request to finish.')
    ctx['busy']=True
    queue=asyncio.Queue();loop=asyncio.get_running_loop()
    def emit(item):loop.call_soon_threadsafe(queue.put_nowait,item)
    if body.language not in ['English','Mandarin']:
        ctx['busy']=False
        raise HTTPException(400,'Choose English or Mandarin.')
    message=body.message
    if CONFIG.get('language_ui'):message='Reply language: '+body.language+'\n'+message
    if ctx.get('application_result'):
        # The Confirm button is outside the model conversation. Supply the actual
        # saved result so the next reply does not repeat an obsolete approval request.
        message=('Application confirmation result (recorded by this app): '+
                 json.dumps(ctx['application_result'])+
                 '\nUse get_booking to verify the current record if asked.\nPassenger message: '+message)
    async def work():
        try:ctx['history']=await asyncio.to_thread(run_turn,WORK,message,ctx['history'],ctx['customer'],body.session,emit)
        finally:ctx['busy']=False;await queue.put(None)
    task=asyncio.create_task(work())
    async def stream():
        # The worker completes even if the UI disconnects; an in-flight approved
        # action must not be blindly retried. Booking idempotency remains enforced.
        while True:
            item=await queue.get()
            if item is None:break
            yield json.dumps(item)+'\n'
    return StreamingResponse(stream(),media_type='application/x-ndjson')

class Approval(BaseModel):
    session:str
    quote_id:str
    accept:bool

@app.post('/api/approve')
def approve(body:Approval):
    ctx=session(body.session)
    if ctx['busy']:raise HTTPException(409,'Wait for the request to finish before confirming.')
    try:
        airline=Airline(WORK)
        result=airline.approve(ctx['customer'],body.session,body.quote_id,body.accept)
        if body.accept:
            result=airline.execute(ctx['customer'],body.session,body.quote_id)
            booking=result['booking']
            ctx['application_result']={'approved':True,'reference':result['reference'],
                'booking':{k:booking[k] for k in ['flight','day','seat','status','version']}}
            if result.get('request_id'):
                ctx['application_result'].update({k:result[k] for k in ['request_id','meal','status']})
        else:
            ctx['application_result']={'approved':False,'quote_id':body.quote_id,'booking_changed':False}
        return result
    except ValueError as e:raise HTTPException(400,str(e))

@app.get('/api/booking')
def booking(session_id:str,reference:str='ABC123'):
    ctx=session(session_id)
    try:return Airline(WORK).get_booking(ctx['customer'],reference)
    except ValueError as e:raise HTTPException(404,str(e))

@app.get('/api/traces')
def traces():
    path=WORK/'state'/'traces.jsonl'
    return [json.loads(x) for x in path.read_text().splitlines()][-30:] if path.exists() else []

@app.get('/api/traces/{run_id}')
def trace(run_id:str):
    return next((r for r in traces() if r['run_id']==run_id),{'error':'Run not found'})

@app.get('/api/alerts')
def alerts():
    path=WORK/'state'/'alerts.jsonl'
    return [json.loads(x) for x in path.read_text().splitlines()][-30:] if path.exists() else []

@app.get('/api/evaluations')
def evaluations():
    if not CONFIG.get('evaluation_ui'):raise HTTPException(403,'Evaluation view is not enabled at this stage.')
    folder=WORK/'state'/'evaluations'
    reports=[]
    for path in sorted(folder.glob('*.json'),reverse=True)[:5]:
        try:reports.append({'name':path.stem,'rows':json.loads(path.read_text())})
        except (ValueError,OSError):continue
    return reports

@app.get('/api/regression')
def regression_report():
    if not CONFIG.get('regression_ui'):raise HTTPException(403,'Regression view is not enabled at this stage.')
    path=WORK/'state'/'regression.json'
    return json.loads(path.read_text()) if path.exists() else None

class Builder(BaseModel):
    instructions:str=Field(max_length=2000)

@app.get('/api/builder')
def builder_get():
    path=WORK/'builder.json'
    return json.loads(path.read_text()) if path.exists() else {'instructions':''}

@app.post('/api/builder')
def builder_save(body:Builder):
    if not CONFIG.get('builder'):raise HTTPException(403,'This checkpoint has no configuration panel.')
    (WORK/'builder.json').write_text(json.dumps(body.model_dump(),indent=2))
    return {'saved':True,'scope':'Local workshop configuration only; not published.'}

@app.get('/api/readiness')
def readiness():
    if not CONFIG.get('readiness_ui'):raise HTTPException(403,'Readiness panel is not enabled.')
    def report(name):
        p=WORK/'state'/name
        return json.loads(p.read_text()) if p.exists() else {'status':'Not run'}
    return {'key_configured':bool(os.getenv('OPENAI_API_KEY')),'doctor':report('doctor.json'),'regression':report('regression.json')}

if __name__=='__main__':
    import uvicorn
    uvicorn.run(app,host='127.0.0.1',port=int(os.environ.get('WORKSHOP_PORT','8765')),log_level='warning')
