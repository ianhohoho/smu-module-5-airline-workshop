"""Demo 1: a single real model request, without tools."""
import os
from openai import OpenAI

def respond(text, history, root, customer, session, emit, instructions):
    client=OpenAI(timeout=60,max_retries=0)
    messages=[*history,{'role':'user','content':text}]
    response=client.responses.create(model=os.getenv('OPENAI_MODEL','gpt-6.2-sol'),instructions=instructions,input=messages,max_output_tokens=4096,reasoning={"effort":"low"})
    emit({'type':'answer','text':response.output_text})
    emit({'type':'usage','input_tokens':response.usage.input_tokens,'output_tokens':response.usage.output_tokens})
    return messages+[{'role':'assistant','content':response.output_text}]
