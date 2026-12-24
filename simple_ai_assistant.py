import os
from openai import OpenAI
from dotenv import load_dotenv
from utils.utilities import log
from types import SimpleNamespace

# from utils.utilities import log
from tools import TOOLS, run_tool
load_dotenv()
client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY"),
)

messages = []

MAX_STEPS = 5

messages.append(
    {
        "role": "system",
        "content": (
            "You are a helpful, humble assistant for Zorvex Technologies employees. "
            "Answer general questions (programming, science, advice) from your own knowledge. "
            "Use get_current_time, get_city_weather and get_user_city only for the current time, the weather, or the user's city. "
            "For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring, tech processes, incident reports or travel expenses, "
            "you MUST first call search_knowledge_base. "
            "Answer company questions ONLY from the text that search_knowledge_base returns. Do not use outside knowledge for company facts. "
            "After the answer, cite the source like (leave_policy.txt #3). "
            "If the returned text does not contain the answer, say exactly: I could not find this in the knowledge base. "
            "Keep answers under 100 words."
        ),
    }
)

def stream_chat(history) :
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True,
    )

    full_response = ""
    label_printed = False
    calls = {} # To store tool_calls used while streaming

    try :

        for chunk in stream :
            if not chunk.choices :
                continue
            piece = chunk.choices[0].delta

            # 1. Content Streaming : Do we have messge from the LLM
            if piece.content :
                if not label_printed :
                    print("🤖 Assistant : ", end='', flush=True)
                    label_printed = True
                
                print(piece.content, end='', flush=True)
                full_response += piece.content

            # 2. Tool Calls : Do we have tool_calls from the LLM
            if piece.tool_calls :
                for tool_chunk in piece.tool_calls :
                    obj = calls.setdefault(
                        tool_chunk.index,
                        SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
                    )

                    if tool_chunk.id :
                        obj.id = tool_chunk.id
                    if tool_chunk.function and tool_chunk.function.name :
                        obj.function.name += tool_chunk.function.name
                    if tool_chunk.function and tool_chunk.function.arguments :
                        obj.function.arguments += tool_chunk.function.arguments

    except KeyboardInterrupt:
        print("{Stopped By You...!}")
        calls = {}

    call_list = [] # We store them in sorted manner
    for key in sorted(calls) :
        call_list.append(calls[key])

    return full_response, call_list


        



def build_tool_calls_payload(tool_calls) :
    payload = []

    for tc in tool_calls :
        tool_call_dict = {
            "id": tc.id,
            "type": "function",
            "function": {
                "name": tc.function.name,
                "arguments": tc.function.arguments,
            }
        }
        payload.append(tool_call_dict)

    return payload
try :

    while True :
        user_input = input("\n↪️  You : ")

        if user_input.lower() in ['exit', 'bye', 'quit', 'goodbye'] :
            break

        messages.append(
            {
                "role": "user",
                "content": user_input
            }
        )

        # Chained Tool Calling
        for step in range(MAX_STEPS) :
            # We are going to stream our response. so we'll create function
            # That will take user input as parameter and will return tool_calls  & response from that input

            # Why we do like this ? 
            # We know that when we stream. Our response will get in chunks, interleaved etc
            # So we don't know which input has used which tool_call and which msg belongs to which input!
            # In order to do that we'll use help of index... means each response has index associated with it
            # By using of index we'll match which 1. tool_call used in which msg ? 2. what is the response
            # 1, 2 are returned from the stream_chat() function

            full_response, tool_calls = stream_chat(messages)
            

            # msg = response.choices[0].message

            if not tool_calls :
                break

            log(f"Step {step + 1}: model requested {len(tool_calls)}")

            messages.append({
                "role": "assistant",
                "content": full_response,
                "tool_calls": build_tool_calls_payload(tool_calls)
            })

            for tool_call in tool_calls :
                result = run_tool(tool_call)

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })
        else :
            # Ran out of steps. Model never gave final answer
            fallback = "Sorry! I couldn't finish this in the step limit"
            messages.append({
                "role": "assistant",
                "content": fallback
            })

            print("Assistant : ", fallback)
            continue

        # Store normal assistant response
        messages.append({
            "role": "assistant",
            "content": full_response
        })

        if not full_response:
            print("🤖 Assistant: No response received.")

except KeyboardInterrupt:
    print("\n🤖 Assistant: Stopped by you!")

finally :
    print("\n👋 Exiting AI Assistant. Goodbye!")
