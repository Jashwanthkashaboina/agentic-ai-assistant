import os
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CHAT_HISTORY_FOLDER = os.getenv("CHAT_HISTORY")

def save_chat(path, messages) :
    os.makedirs(CHAT_HISTORY_FOLDER, exist_ok=True)

    if path is None:
        fileName = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".json"
        path = os.path.join(CHAT_HISTORY_FOLDER, fileName)
    data = {
        "title": messages[0]["content"][:40], # show first 40 words from the chat
        "updatedAt": datetime.now().strftime("%Y-%m-%d_%H-%M-%S"),
        "messages": messages,
    }

    # Write into a temp file first and then replace original file at once
    tmp_file = path + ".tmp"
    with open(tmp_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    os.replace(tmp_file, path)

    return path



# Load chat. Returns none if the file is missing
def load_chat(path) :
    with open(path, 'r', encoding='utf-8') as f :
        data = json.load(f)
    return data

# List saved chats, most recently used first
def list_chats() :
    if not CHAT_HISTORY_FOLDER :
        return []
    chats = []

    for filename in os.listdir(CHAT_HISTORY_FOLDER) :
        if not filename.endswith('.json') :
            continue
        path = os.path.join(CHAT_HISTORY_FOLDER, filename)
        data = load_chat(path)
        chats.append({
            "path": path,
            "title": data.get("title", "(untitled)"),
            "updatedAt": data.get("updatedAt", ""),
            "count": len(data.get("messages", [])),
        })

    chats.sort(key=lambda c: c["updatedAt"], reverse=True)
    return chats