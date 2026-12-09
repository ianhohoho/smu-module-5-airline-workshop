from pathlib import Path
import json,re,shutil
R=Path(__file__).resolve().parents[1]

def change(p, old, new):
    s=p.read_text()
    if new in s:return
    assert old in s,(str(p),old[:70])
    p.write_text(s.replace(old,new))

EXTRA_TOOLS='''
def get_baggage_allowance(airline, customer, booking_reference):
    booking=airline.get_booking(customer,booking_reference)
    if 'error' in booking:return booking
    weight={'Flex':30,'Lite':20}.get(booking['fare'])
    if weight is None:return {'error':'Allowance unavailable. Contact support.'}
    return {'reference':booking['reference'],'fare':booking['fare'],'checked_kg':weight,
            'source':'Fictional workshop allowance','sports_equipment':'No rule supplied. Contact support.'}

def get_airport_services(airport_code):
    services={'SIN':{'lounge':'East Lounge','lounge_hours':'06:00–23:00','assistance_hours':'24 hours'},
              'NRT':{'lounge':'North Lounge','lounge_hours':'07:00–21:00','assistance_hours':'07:00–22:00'}}
    code=airport_code.upper()
    return {'airport':code,**services[code]} if code in services else {'error':'Airport information unavailable.'}

'''
DEFS=""" 'get_baggage_allowance': ('Read the fictional baggage allowance for an owned booking.', {'booking_reference':'Owned booking reference'}),
 'get_airport_services': ('Read fictional lounge and assistance services for an airport.', {'airport_code':'IATA airport code such as SIN'}),
 'quote_meal_request': ('Propose a meal request. Does not save or approve it.', {'reference':'Owned booking reference','meal':'vegetarian or child meal'}),
 'save_meal_request': ('Save an already button-approved meal proposal.', {'quote_id':'Approved meal proposal ID'}),
"""
MEALQUOTE="""            elif kind=='meal':
                if reference.upper()!='ABC123':raise ValueError('Meal eligibility is not supplied for this booking.')
                if target not in ['vegetarian','child meal']:raise ValueError('Choose vegetarian or child meal.')
                detail={'meal':target,'total':0,'eligibility':'Fictional ABC123 fixture is more than 24 hours from departure.'}
"""
MEALSAVE="""            elif q['kind']=='meal':
                result={'request_id':'MEAL-'+quote_id,'reference':q['reference'],'meal':q['meal'],
                        'status':'request saved','booking':booking}
                self.save(db,'_meal:'+quote_id,result)
                db.execute('UPDATE quotes SET result=? WHERE id=?',(json.dumps(result),quote_id))
                return result
"""
SEATMAP='''@mcp.tool
def get_seat_map(flight_id: str) -> dict:
    """Read available seats in the fictional map. This never reserves a seat."""
    if flight_id!='SQ-DEMO-21':return {'error':'Seat map unavailable for this flight.'}
    seats=[{'seat':'18A','position':'window','available':True},
           {'seat':'18B','position':'middle','available':False},
           {'seat':'18C','position':'aisle','available':True}]
    return {'flight_id':flight_id,'seats':[s for s in seats if s['available']]}

'''

for n in range(23):
    d=R/'checkpoints'/str(n)
    c=json.loads((d/'config.json').read_text())
    c.update(language_ui=n>=1,evidence_ui=n>=5,managed_session_ui=n==13,
             style_presets=n in [14,22],slow_tool_alerts=n>=15,readiness_ui=n>=22)
    (d/'config.json').write_text(json.dumps(c,indent=2)+'\n')
    # Shared transport supplies the selector, but it becomes visible in Demo 1.
    change(d/'runner.py',"    model_text=redact(text)","    model_text=redact(text)") if False else None
    change(d/'tools.py','def schemas(names):',EXTRA_TOOLS+'def schemas(names):')
    change(d/'tools.py','DEFINITIONS = {\n','DEFINITIONS = {\n'+DEFS)
    change(d/'tools.py',"            if name=='get_customer':", "            if name=='get_baggage_allowance': result=get_baggage_allowance(a,c,arguments['booking_reference'])\n            elif name=='get_airport_services': result=get_airport_services(arguments['airport_code'])\n            elif name=='quote_meal_request': result=a.quote(c,s,arguments['reference'],'meal',arguments['meal'])\n            elif name=='get_customer':")
    change(d/'tools.py',"'update_booking':'update'}[name]","'update_booking':'update','save_meal_request':'meal'}[name]")
    change(d/'business.py',"            elif kind=='cancel':",MEALQUOTE+"            elif kind=='cancel':")
    change(d/'business.py',"            elif q['kind']=='cancel':",MEALSAVE+"            elif q['kind']=='cancel':")
    code=(d/'agent.py').read_text()
    match=re.search(r'^ALLOWED = (.+)$',code,re.M)
    if match:
        import ast
        names=ast.literal_eval(match.group(1))
        names+=([x for x in ['get_baggage_allowance'] if x not in names] if n>=3 else [])
        names+=([x for x in ['get_airport_services'] if x not in names] if n>=8 else [])
        names+=([x for x in ['quote_meal_request','save_meal_request'] if x not in names] if n>=12 else [])
        code=code[:match.start(1)]+repr(names)+code[match.end(1):]
        (d/'agent.py').write_text(code)
    if n>=6:
        pol=json.loads((d/'policies.json').read_text())
        if not any(x['id']=='special-meals' for x in pol):
            pol.append({'id':'special-meals','title':'Special meal vegetarian child deadline policy',
                        'text':'Fictional international flights: vegetarian or child meal requests require at least 24 hours before departure. Within 24 hours no special-meal requests are accepted. Nut-free certification and medical-diet rules are not supplied. An information answer does not submit a request.'})
        (d/'policies.json').write_text(json.dumps(pol,indent=2)+'\n')
    if n>=10:change(d/'mcp_server.py',"if __name__=='__main__':",SEATMAP+"if __name__=='__main__':")
    if n>=12:
        p=d/'instructions.txt';s=p.read_text()
        note='\nFor meal requests use quote_meal_request. Do not claim a request is saved until the approved action returns a request ID. Use the confirmation controls.\n'
        if note not in s:p.write_text(s+note)
    if n==13:
        change(d/'agent.py',"    emit({'type':'answer','text':result.output_text})", "    emit({'type':'managed_session','session_id':result.session_id,'fresh':not bool(history)})\n    emit({'type':'answer','text':result.output_text})")
    if n>=15:
        change(d/'runner.py',"    def event(item):", "    tool_started={}\n    def event(item):\n        item=dict(item)\n        if item.get('type')=='tool_start':\n            tool_started[item['name']]=time.perf_counter()\n            if config.get('slow_tool_alerts') and (root/'state'/'slow-tool.flag').exists():time.sleep(2.5)\n        if item.get('type')=='tool_result' and item.get('name') in tool_started:\n            item['duration_ms']=round((time.perf_counter()-tool_started.pop(item['name']))*1000,1)")
        anchor="        event({'type':'metrics'"
        change(d/'runner.py',anchor,"        if config.get('trace') and config.get('slow_tool_alerts'):\n            for item in record['events']:\n                if item.get('type')=='tool_result' and item.get('duration_ms',0)>2000:\n                    with (state/'alerts.jsonl').open('a') as f:\n                        f.write(json.dumps({'run_id':record['run_id'],'tool':item['name'],'duration_ms':item['duration_ms'],'message':'Slow tool: '+item['name'],'owner':'Workshop support','trace':'/api/traces/'+record['run_id']})+'\\n')\n"+anchor)
    if n>=17:shutil.copy(Path(__file__).parent/'context_benchmark.py',d/'context_benchmark.py')
    if n>=19:change(d/'guardrails.py','MASK_PHONE = False','MASK_PHONE = True')
    if n>=21:
        change(d/'regression.py',"if __name__=='__main__':",(Path(__file__).parent/'regression_cases.txt').read_text()+"\nif __name__=='__main__':")
        change(d/'regression.py',"{'scope':'Deterministic business rules; no live model calls','tests':result.rows}","{'scope':'Deterministic business rules; no live model calls','timestamp':__import__('time').time(),'tests':result.rows}")
    # Frontend additions are gated by the checkpoint flags returned by health.
    p=d/'frontend/app.js'
    change(p,"let features = {};","let features = {};\nlet evidenceTurn = null;")
    change(p,"    const text = $('input').value.trim();","    const text = $('input').value.trim();") if False else None
    change(p,"  const text = $('input').value.trim();","  const text = $('input').value.trim();\n  evidenceTurn = null;")
    change(p,"body:JSON.stringify({session, message:text})","body:JSON.stringify({session, message:text, language:$('reply-language')?.value || 'English'})")
    change(p,"  if (event.type === 'answer') message(event.text);", "  if (event.type === 'managed_session') { $('managed-id').textContent = (event.fresh ? 'Fresh session · ' : 'Session · ') + event.session_id; }\n  else if (event.type === 'answer') message(event.text);")
    change(p,"    const failed = event.type === 'tool_result'", "    if (features.evidence_ui && event.type === 'tool_result') {\n      if (!evidenceTurn) { evidenceTurn=node('details'); evidenceTurn.append(node('summary','Where this answer came from')); $('messages').append(evidenceTurn); }\n      evidenceTurn.append(node('strong',event.name + (event.result?.error ? ' · Error' : ' · Result')),node('pre',JSON.stringify(event.result,null,2)));\n    }\n    const failed = event.type === 'tool_result'")
    change(p,"  } else if (q.kind === 'update') {", "  } else if (q.kind === 'meal') {\n    box.append(node('p','Meal: '+q.meal+'. No fee. This is a fictional meal request.'));\n  } else if (q.kind === 'update') {")
    change(p,"          message(booking.status === 'cancelled'", "          if (result.request_id) message('Saved meal request '+result.request_id+' · '+result.meal);\n          else message(booking.status === 'cancelled'")
    change(p,"    features = health.features || {};", "    features = health.features || {};\n    demoControls(health);")
    s=p.read_text();extra=(Path(__file__).parent/'frontend-additions.js').read_text()
    if '// Integrated demo controls' not in s:p.write_text(s+'\n'+extra)

for n in range(23):
    p=R/'checkpoints'/str(n)/'frontend/app.js'
    text=p.read_text()
    if "if ($('managed-id')) $('managed-id').textContent" not in text:
        text=text.replace("async function start() {", "async function start() {\n  if ($('managed-id')) $('managed-id').textContent='New session on next message';")
        p.write_text(text)
