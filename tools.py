import json
import requests 
from rag import search
from datetime import datetime
from utils.utilities import log

def get_current_time() :
    return datetime.now().strftime("%d/%m/%Y, %H:%M:%S")

def get_city_weather(city) :
    url = f"https://wttr.in/{city}"
    response = requests.get(url, timeout=10)
    response.raise_for_status() # It will raise HTTPError if something goes wrong with response
    return response.text

def get_city_name():
    return "Bangalore"

def search_knowledge_base(query):
    results = search(query, top_k=3)

    log(f"📚 Knowledge base search: {query}")
    for r in results:
        log(f"   {r['score']:.2f} - {r['source']} #{r['chunk_id']}")

    # We will send all the text in the form of string
    blocks = []

    for res in results :
        srcFileName = res["source"]
        srcChunkId = res["chunk_id"]
        srcChunkText = res["text"]

        # create a header
        header = f"[{srcFileName} #{srcChunkId}]"
        block = f"{header}\n{srcChunkText}"
        blocks.append(block)

    return '\n\n'.join(blocks)    



TOOLS = [
    {
        # Tool - 1
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns current date and time",
            "parameters": {
                "type": "object",
                "properties": {}
            } 
        }
    }, 
    {
        # Tool - 2
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Returns current weather of city. And always reply with in 30 words",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Name of the city"
                    }
                },
                # Mandatory Argument...Like this function may be called without argument
                # In order to prevent that we mention city must be required
                "required": ["city"] 
            }
        }
    },
    {
        # Tool - 3
        "type": "function",
        "function": {
            "name": "get_city_name",
            "description": "Use this when user enters my_city or where do I live this kind of!",
            "parameters":{
                "type": "object",
                "properties": {},
                
            },
        }
    },
    {
        # Tool - 4
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Searches the knowledge base of a company Related to leave, medical, HR, root-cause-analysis etc"
                            "Use it for any company relateed documents or policies. Finally, Returns the most relevant chunks",
            
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type" : "string",
                        "description": "The users question, re-written as short self-contained search query",
                    }
                },
                "required" : ["query"]
            },
        }
    },
]


# To use the function in future this mapping is required
FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time": get_current_time,
    "get_city_weather": get_city_weather,
    "get_city_name": get_city_name,
    "search_knowledge_base": search_knowledge_base,
}


def run_tool(tool_call) :
    func_name = tool_call.function.name
    func_args = {}

    try:
        func_args = json.loads(tool_call.function.arguments or "{}")
        # Deployment Logs
        log(f"  {func_name}({func_args})")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        result = fn(**func_args)
    except Exception as e :
        result = f"Error while running {func_name}: {e}"

    # Deployment Log
    log(f"  ->{result}")

    return str(result)