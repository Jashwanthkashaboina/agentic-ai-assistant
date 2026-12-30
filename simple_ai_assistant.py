import os
from openai import OpenAI
from dotenv import load_dotenv
from utils.utilities import log
from types import SimpleNamespace
import long_term_memory
from chat_history.memory import list_chats, load_chat, save_chat

# from utils.utilities import log
import mcp_client
import atexit
from tools import TOOLS as LOCAL_TOOLS, run_tool as run_local_tool


load_dotenv()
client = OpenAI(
    base_url = os.getenv("BASE_URL"),
    api_key = os.getenv("API_KEY"),
)

mcp_client.start()
atexit.register(mcp_client.stop)

SYSTEM_PROMPT = {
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
        "when user tells ONE lasting thing about them such as their name "
        "or how they want answers like short & crisp, detailed format, "
        "These details should be remembered for future chats. Call remember_facts once. "
        "Don't use it for questions or one-time requests. "
        "Keep answers under 100 words."
    ),
}


long_term_memory.init_db()
saved_facts = long_term_memory.list_facts()

if saved_facts :
    lines = ""

    for row in saved_facts :
        fact = row[1]
        lines = lines + "-" + fact + "\n"
    
    SYSTEM_PROMPT["content"] += "\n\nKnown facts about the user\n\n" + lines


messages = [SYSTEM_PROMPT]
chat_file_path = None

TOOLS = LOCAL_TOOLS + mcp_client.TOOLS

MAX_STEPS = 5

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


# The router : decides where a tool call goes -> Local Tool or MCP Tool
def run_tool(tool_call):
    if tool_call.function.name in mcp_client.NAMES:
        return mcp_client.run_tool(tool_call)

    return run_local_tool(tool_call)



# Print the saved chats as numbered list

def show_chats(chats):

    chat_num = 1

    for chat in chats:
        print(
            f"{chat_num}. {chat['title']} "
            f"({chat['count']} messages) "
            f"(Last UpdatedAt: {chat['updatedAt']})"
        )

        chat_num += 1




try :

    # Before starting new chat. Ask the user to Do you want to resume old chat ?
    prev_chats = list_chats()

    if prev_chats :
        last_chat = prev_chats[0]
        answer = input(
            f"Want to resume your old chat: {last_chat['title']} (Y/N)"
        )


        if answer.upper() == 'Y' :
            data = load_chat(last_chat["path"])
            if data is not None:
                messages = [SYSTEM_PROMPT] + data["messages"]
                chat_file_path = last_chat["path"]
                print(
                    f"🔁 Resumed: {last_chat['title']} "
                    f"({len(data['messages'])} messages)"
                )

    # Chat Loop Starts
    while True :
        user_input = input("\n↪️  You : ")

        if user_input.lower() in ['exit', 'bye', 'quit', 'goodbye'] :
            break

        # Now user can give commands like /new, /resume, /NEW, /RESUME

        command = user_input.strip().lower()

        if command == '/new' :
            messages=[SYSTEM_PROMPT]
            chat_file_path = None
            print("Started a New Chat...")
            continue

        if command == "/memory":
            facts = long_term_memory.list_facts()
            print("\n".join(f"{fact_id}. {fact}" for fact_id, fact in facts) or "No saved facts yet.")
            continue


        # To see all available chats
        if command == '/chats':
            chats = list_chats()

            if chats:
                show_chats(chats)
            else:
                print("No saved chats available.")

            continue

        
        if command == '/resume':

            chats = list_chats()

            if not chats:
                print("No chats to resume")
                continue

            show_chats(chats)

            choice = input(
                "Enter the chat number (Press Enter to cancel): "
            ).strip()

            if not choice:
                continue

            try:
                choice = int(choice)
            except ValueError:
                print("Invalid input")
                continue

            if choice < 1 or choice > len(chats):
                print("Invalid Choice")
                continue

            selected_chat = chats[choice - 1]
            data = load_chat(selected_chat["path"])

            if data is not None:
                messages = [SYSTEM_PROMPT] + data["messages"]
                chat_file_path = selected_chat["path"]

                print(f"🔄 Resumed [{selected_chat['title']}] ({len(data['messages'])} messages)")
                continue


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
            # At 0th index system prompt is present
            chat_file_path = save_chat(chat_file_path, messages[1:])
            continue

        # Store normal assistant response
        messages.append({
            "role": "assistant",
            "content": full_response
        })
        chat_file_path = save_chat(chat_file_path, messages[1:])

        if not full_response:
            print("🤖 Assistant: No response received.")

except KeyboardInterrupt:
    print("\n🤖 Assistant: Stopped by you!")

finally :
    print("\n👋 Exiting AI Assistant. Goodbye!")
