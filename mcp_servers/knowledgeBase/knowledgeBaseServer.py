from fastmcp import FastMCP
from rag import search
import logging

logger = logging.getLogger(__name__)
mcp = FastMCP('Knowledge-Base Server')

@mcp.tool()
def search_knowledge_base(query):
    """Searches the Zorvex technologies Knowledge Base : leave, medical, HR related docs"""
    results = search(query, top_k=3)

    logger.info(f"📚 Knowledge base search: {query}")
    for r in results:
        logger.info(f"   {r['score']:.2f} - {r['source']} #{r['chunk_id']}")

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

mcp.run()