"""Demo 8: managed sessions, same application tools. Requires Agents API access.
No sandbox is needed: this airline agent only calls our external functions.
"""
import os
import json
from pathlib import Path
from openai import OpenAI
from tools import Tools, schemas

ALLOWED = ['get_customer', 'get_booking', 'search_policy', 'search_flights', 'quote_flight_change', 'change_flight', 'get_baggage_allowance', 'get_airport_services', 'quote_meal_request', 'save_meal_request']


def respond(text, history, root, customer, session, emit, instructions):
    client=OpenAI(timeout=60,max_retries=0)
    dispatcher=Tools(root,customer,session,emit,ALLOWED)
    def make_handler(name):
        # JSON text avoids confusing a list of flights with typed output parts.
        return lambda arguments: json.dumps(dispatcher.call(name,arguments))
    handlers={name:make_handler(name) for name in ALLOWED}
    if history:
        stream=client.beta.agents.sessions.stream(history[0],input=text,tool_handlers=handlers)
    else:
        stream=client.beta.agents.sessions.create(
            agent={'model':os.getenv('AGENTS_MODEL','gpt-6.2-sol'),'instructions':instructions,'tools':[{k:v for k,v in tool.items() if k!='strict'} for tool in schemas(ALLOWED)]},
            environment={'type':'none'},input=text,stream=True,tool_handlers=handlers,
        )
    ledger=Path(root)/'state'/'managed_sessions.json'
    def remember(session_id):
        # Remember creation immediately, even if the turn later fails.
        ledger.parent.mkdir(parents=True,exist_ok=True)
        ids=json.loads(ledger.read_text()) if ledger.exists() else []
        if session_id not in ids:
            ids.append(session_id);ledger.write_text(json.dumps(ids))
    collection = stream.with_result_collection()
    with collection as events:
        for event in events:
            if event.type=='agent.session.created': remember(event.session.id)
            emit({'type':'managed_event','name':event.type})
        result=events.get_final_result()
    remember(result.session_id)
    emit({'type':'managed_session','session_id':result.session_id,'fresh':not bool(history)})
    emit({'type':'answer','text':result.output_text})
    return [result.session_id]
