
<h3 align="center">🤖 Agentic AI Assistant</h3> 
<p align="center">
  <strong>A Python-based AI assistant exploring LLMs, Tool Calling, RAG, MCP, and Agentic AI.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/LLM-OpenAI%20SDK-412991?logo=openai&logoColor=white" alt="LLM" />
  <img src="https://img.shields.io/badge/RAG-Implemented-2ea44f" alt="RAG" />
  <img src="https://img.shields.io/badge/MCP-Integrated-blueviolet" alt="MCP" />
  <img src="https://img.shields.io/badge/Status-Learning%20%26%20Development-orange" alt="Status" />
</p>

---

## 📌 About

**Agentic AI Assistant** is a Python-based project I'm building to understand how modern AI assistants work under the hood.

Instead of relying on a simple prompt-and-response approach, this project explores how an LLM can interact with external tools, retrieve information from custom knowledge bases, maintain conversational context, and communicate with external tool servers through the Model Context Protocol (MCP).

The goal is to learn and implement the core building blocks behind **LLM-powered applications and agentic systems**.

## ✨ Features

### 🧠 LLM Integration
- Integrates LLMs using the OpenAI Python SDK.
- Supports configurable API endpoints and models.
- Streams responses instead of waiting for the complete output.
- Handles model-generated tool calls.

### 🔧 Function Calling & Tool Integration
- Allows the LLM to request external functions.
- Executes tools based on model-generated arguments.
- Supports multiple tools through a function registry.
- Handles chained tool calls, where the model can request additional tools based on previous results.

### 📚 Retrieval-Augmented Generation (RAG)
A custom RAG pipeline that allows the assistant to answer questions using external documents.

Implemented workflow:
1. Load documents from a knowledge base.
2. Split documents into smaller chunks.
3. Generate vector embeddings.
4. Store embeddings alongside their source text.
5. Convert user queries into embeddings.
6. Calculate cosine similarity.
7. Retrieve the most relevant chunks.
8. Pass retrieved context to the LLM.

Additional capabilities:
- Source-aware retrieval.
- Top-K similarity search.
- Persistent vector storage using JSON.
- Knowledge-base search through tool calling.

### 🔌 Model Context Protocol (MCP)
Exploring standardized communication between AI applications and external tools using MCP.

- Built an MCP server using FastMCP.
- Connects to the server using the MCP Python client.
- Discovers available tools dynamically.
- Converts MCP tool definitions into the LLM-compatible function format.
- Invokes remote tools through the MCP client.
- Uses standard input/output (stdio) transport.

### 💬 Conversational Memory
- Maintains conversation history across interactions.
- Saves conversations locally.
- Supports resuming previously saved chats.
- Preserves message context for continued conversations.

### 🌦️ External Tools
- Weather information using `wttr.in`.
- Knowledge-base search.
- Additional utility tools exposed through MCP.

### 🖥️ Local LLM Exploration
- Experimenting with locally hosted models through Ollama.
- Exploring the integration of local models into AI assistant workflows.

---

## 🏗️ Architecture

The following diagram illustrates the overall flow of the assistant.

```mermaid
flowchart TD
    U["👤 User"] --> A["Python AI Assistant"]
    A --> H["Conversation History"]
    A --> L["LLM API"]

    L --> D{"Tool required?"}
    D -->|No| R["Stream response"]
    D -->|Yes| T["Tool Router"]

    T --> LT["Local Tools"]
    T --> M["MCP Client"]

    LT --> W["Weather Tool"]
    LT --> K["Knowledge Base Search"]

    M --> S["MCP Server"]
    S --> MT["MCP Utility Tools"]

    K --> Q["RAG Pipeline"]
    Q --> E["Generate Embeddings"]
    E --> V["Vector Store"]
    V --> C["Cosine Similarity Search"]
    C --> X["Retrieved Context"]

    W --> O["Tool Result"]
    MT --> O
    X --> O

    O --> L
    R --> U
```

### 🔄 RAG Pipeline

```mermaid
flowchart TD
    A["Knowledge Base Documents"] --> B["Load Documents"]
    B --> C["Chunk Documents"]
    C --> D["Generate Embeddings"]
    D --> E["Store Vectors"]

    F["User Query"] --> G["Generate Query Embedding"]
    G --> H["Cosine Similarity"]
    E --> H
    H --> I["Rank & Retrieve Top-K Chunks"]
    I --> J["Provide Context to LLM"]
    J --> K["Generate Answer"]
```

---

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| LLM Integration | OpenAI Python SDK |
| AI Concepts | LLMs, Tool Calling, Agentic AI |
| RAG | Embeddings, Chunking, Cosine Similarity |
| Numerical Computing | NumPy |
| MCP | FastMCP, MCP Python Client |
| HTTP Requests | Requests |
| Configuration | Python-dotenv |
| Local Models | Ollama |
| Data Persistence | JSON, Local File Storage |

---

## 📂 Project Structure

```text
agentic-ai-assistant/
│
├── chat_history/
├── knowledge_base/
├── mcp_servers/
├── tests/
├── utils/
├── .env
├── .gitignore
├── mcp_client.py
├── rag.py
├── simple_ai_assistant.py
├── tools.py
└── README.md
```

*Note: The structure above represents the main modules; individual files and folders may evolve as the project develops.*

---

## 🧩 Key Concepts Explored

This project is also a hands-on learning journey through the following concepts:

- **Large Language Models (LLMs):** How language models process prompts and generate responses.
- **Prompt Engineering:** Guiding model behavior through system instructions.
- **Function Calling:** Allowing models to request external functions.
- **RAG:** Grounding LLM responses in external knowledge.
- **Vector Embeddings:** Representing text as numerical vectors.
- **Cosine Similarity:** Measuring semantic similarity between vectors.
- **MCP:** Standardizing communication between AI applications and external tools.
- **Conversational Memory:** Maintaining context across interactions.
- **Agentic AI:** Building systems that can reason, use tools, and work toward a goal.
---
  <p align="center"> ⭐ If you find this project interesting, consider giving it a star! </p>
