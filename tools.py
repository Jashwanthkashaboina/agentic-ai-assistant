import json
import requests 
from rag import search
from utils.utilities import log
import long_term_memory

def get_city_weather(city) :
    url = f"https://wttr.in/{city}"
    response = requests.get(url, timeout=10)
    response.raise_for_status() # It will raise HTTPError if something goes wrong with response
    return response.text

def search_knowledge_base(query):
    results = search(query, top_k=3)

    log(f"📚 Knowledge base search: {query}")
    for r in results:
        log(f"   {r['score']:.2f} - {r['source']} #{r['chunk_id']}")

    # We will combine all chunks in to a string and send it to LLM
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


def remember_facts(fact):
    long_term_memory.add_fact(fact)
    return f"Saved {fact} to Memory."


TOOLS = [
    {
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
    {
        "type": "function",
        "function": {
            "name": "remember_facts",
            "description": (
                "Save one lasting fact about the user, such as their name "
                "or preferred answer style. Do not use it for questions "
                "or one-time requests."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "fact": {
                        "type": "string",
                        "description": "The lasting fact to remember."
                    }
                },
                "required": ["fact"]
            }
        }
    }
]


# To use the function in future this mapping is required
FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_city_weather": get_city_weather,
    "search_knowledge_base": search_knowledge_base,
    "remember_facts": remember_facts,
}


def run_tool(tool_call) :
    func_name = tool_call.function.name
    func_args = {}

    try:
        func_args = json.loads(tool_call.function.arguments or "{}")
        # Deployment Logs
        log(f"  {func_name}({func_args})")
        fn = FUNCTION_NAME_TO_FUNCTION_MAP[func_name]
        # It unpacks the dictionary into keyword arguments.
        # The function executes and its return value is stored in result
        result = fn(**func_args) # In Python, ** is used for dictionary unpacking.
    except Exception as e :
        result = f"Error while running {func_name}: {e}"

    # Deployment Log
    log(f"  ->{result}")

    return str(result)