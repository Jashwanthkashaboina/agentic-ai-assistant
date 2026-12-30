import sys
import json
import asyncio
import threading
from pathlib import Path
from fastmcp import Client

from fastmcp.client.transports import StdioTransport
from utils.utilities import log

SERVER_FILE = str(Path("mcp_servers/utilityServer.py").resolve())
# We store Tools in this list. Because...
# These definitions are passed to the LLM so it knows which tools are available.
TOOLS = []
NAMES = set()

# Global variables
_loop = None
_client = None

# Hand a job to the helper thread and wait for the answer
def _run(coroutine) :
    # asyncio.run_coroutine_threadsafe(coroutine, _loop) 
    # ---> This will return concurrent.futures.Future object
    # .result() = This waits until the coroutine finishes and returns its result.
    return asyncio.run_coroutine_threadsafe(coroutine, _loop).result()

# Pull the plain text out of a tool result
def _result_to_text(result):
    parts = []

    for item in result.content:
        if item.type == "text":
            parts.append(item.text)

    return '\n'.join(parts).strip()

# Turn MCP tool into a format that our func expects
def _reformatTool(tool):
    # MCP server exposes tools using the MCP tool-definition format
    # we convert the MCP tool definition into the format expected by the LLM
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema,
        }
    }

async def _connect():
    print("Executing in:", threading.current_thread().name)

    transport = StdioTransport(command=sys.executable, args=[SERVER_FILE], keep_alive=False)
    client = Client(transport)
    await client.__aenter__()
    return client

# Start to helper thread, connect to server, and discover its tools
def start():
    global _loop, _client

    print("Main Thread:", threading.current_thread().name)

    _loop = asyncio.new_event_loop()
    threading.Thread(target=_loop.run_forever, daemon=True).start()

    print("Current Threads:")
    for t in threading.enumerate():
        print(f"Thread: {t.name}, Alive: {t.is_alive()}")

    _client = _run(_connect())

    for tool in _run(_client.list_tools()) :
        TOOLS.append(_reformatTool(tool))
        NAMES.add(tool.name)

# Run one tool on the server, the same job run_tool does for local tools
def run_tool(tool_call):
    func_name = tool_call.function.name

    try:
        arguments = json.loads(tool_call.function.arguments or "{}")
        log(f"--> {func_name} ({arguments}) [via MCP]")
        result = _run(_client.call_tool(func_name, arguments))
        text = _result_to_text(result)

        if result.is_error :
            text = f"Error while running {func_name} : {text}"
    except Exception as e :
        text = f"Error while running {func_name} : {e}"

    log(f"  ->{text}")
    return text

# Close the connection
def stop():
    global _client

    if _client is not None :
        try:
            _run(_client.__aexit__(None, None, None))
        except Exception as e:
            log(f"Could not close MCP connection clearly: {e}")
        _client = None
