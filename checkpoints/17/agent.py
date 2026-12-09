"""Demo 5: LangChain replaces our handwritten model/tool loop."""
import asyncio
import json
import os
from pathlib import Path
from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
from langchain_openai import ChatOpenAI
from tools import Tools, schemas

ALLOWED = ['get_customer', 'get_booking', 'search_policy', 'get_flight_status', 'quote_flight_change', 'change_flight', 'quote_cancellation', 'cancel_booking', 'quote_seat_update', 'update_booking', 'get_baggage_allowance', 'get_airport_services', 'quote_meal_request', 'save_meal_request']
USE_MCP = True


def normalize_mcp_result(result):
    """Give MCP text errors the same result shape as local tool errors."""
    if isinstance(result, list):
        errors = [block['text'] for block in result
                  if isinstance(block, dict) and block.get('type') == 'text'
                  and isinstance(block.get('text'), str)
                  and block['text'].startswith('Error calling tool ')]
        if errors:
            return {'error': '\n'.join(errors)}
    return result


def respond(text, history, root, customer, session, emit, instructions):
    return asyncio.run(run_agent(text,history,root,customer,session,emit,instructions))


async def run_agent(text, history, root, customer, session, emit, instructions):
    dispatcher=Tools(root,customer,session,emit,ALLOWED)
    local_tools=[]
    for schema in schemas(ALLOWED):
        name=schema['name']
        def handler(_name=name, **kwargs):
            return json.dumps(dispatcher.call(_name,kwargs))
        local_tools.append(StructuredTool.from_function(
            func=handler, name=name, description=schema['description'], args_schema=schema['parameters']))

    async def execute(tools):
        model=ChatOpenAI(model=os.getenv('OPENAI_MODEL','gpt-6.2-sol'),timeout=60,max_retries=0,max_completion_tokens=4096,reasoning_effort="low")
        agent=create_agent(model=model,tools=tools,system_prompt=instructions)
        messages=[*history,{'role':'user','content':text}]
        try:
            result=await agent.ainvoke({'messages':messages},config={'recursion_limit':12})
        finally:
            # Each respond() call owns one asyncio.run loop; close its HTTP client
            # before that loop ends, including when a request or tool fails.
            await model.root_async_client.close()
        for message in result['messages']:
            if message in history: continue
            usage=getattr(message,'usage_metadata',None)
            if usage: emit({'type':'usage',**usage})
        # LangChain content may contain structured text and reasoning blocks.
        # Display only the message text, not the provider's JSON envelope.
        answer=result['messages'][-1].text
        emit({'type':'answer','text':answer})
        return result['messages']

    if USE_MCP:
        from langchain.mcp import MCPAdapter
        # A Path launches the local process over stdio; the adapter owns its lifetime.
        async with MCPAdapter(Path(root)/'mcp_server.py') as adapter:
            remote=await adapter.list_tools()
            wrapped=[]
            for tool in remote:
                async def call_remote(_tool=tool, **args):
                    emit({'type':'tool_start','name':_tool.name,'arguments':args,'transport':'MCP / stdio'})
                    try: result=normalize_mcp_result(await _tool.ainvoke(args))
                    except Exception: result={'error':'MCP tool failed. Check the simulated outage or server log.'}
                    emit({'type':'tool_result','name':_tool.name,'result':result,'transport':'MCP / stdio'})
                    return result
                wrapped.append(StructuredTool.from_function(coroutine=call_remote,name=tool.name,description=tool.description,args_schema=tool.args_schema))
            return await execute(local_tools+wrapped)
    return await execute(local_tools)
