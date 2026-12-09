"""The handwritten agent loop. These are the lines we build in Demo 2."""
import json
import os
from openai import OpenAI
from tools import Tools, schemas

# EDIT: allow tools only after implementing the dispatcher below.
ALLOWED = ['get_customer', 'get_booking', 'search_policy', 'get_baggage_allowance']
MAX_STEPS = 6


def respond(text, history, root, customer, session, emit, instructions):
    client = OpenAI(timeout=35, max_retries=0)
    tools = Tools(root, customer, session, emit, ALLOWED)
    messages = [*history, {'role':'user','content':text}]
    for step in range(MAX_STEPS):
        response = client.responses.create(
            model=os.getenv('OPENAI_MODEL','gpt-6.2-sol'),
            instructions=instructions, input=messages,
            tools=schemas(ALLOWED), max_output_tokens=4096,reasoning={"effort":"low"},
        )
        emit({'type':'usage','input_tokens':response.usage.input_tokens,'output_tokens':response.usage.output_tokens})
        messages.extend(item.model_dump(exclude_none=True) for item in response.output)
        calls = [item for item in response.output if item.type=='function_call']
        if not calls:
            emit({'type':'answer','text':response.output_text})
            return messages
        for call in calls:
            try:
                arguments=json.loads(call.arguments)
                result=tools.call(call.name, arguments)
            except (ValueError,TypeError):
                result={'error':'Invalid tool arguments.'}
            messages.append({'type':'function_call_output','call_id':call.call_id,'output':json.dumps(result)})
    raise RuntimeError('Step limit reached. No further action was taken; simplify the request.')
