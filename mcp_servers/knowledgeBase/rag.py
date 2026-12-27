import os 
import json
import logging
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger(__name__)


client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def get_embedding(text) :
    response = client.embeddings.create(
        model=os.getenv('EMBED_MODEL'),
        input = text
    )

    return response.data[0].embedding

def calculate_cosine_similarity(A, B) :
    dotProd = np.dot(A, B)
    lenA = np.linalg.norm(A)
    lenB = np.linalg.norm(B)

    return dotProd / (lenA * lenB)


def load_documents(folder) :
    documents = []

    for filename in sorted(os.listdir(folder))  :
        if not filename.endswith('.txt') :
            continue

        path = os.path.join(folder, filename)
        with open(path, 'r', encoding='utf-8') as f :
            documents.append(
                {
                    "source": filename,
                    "text": f.read(),
                }
            )

    return documents


def add_embeddings(chunks) :
    for chunk in chunks :
        vector = get_embedding(chunk["text"])
        chunk["vector_embedding"] = vector

    return chunks


def chunk_the_file(document) :
    chunks = []

    chunk_id = 0
    for part in document['text'].split('\n\n') :
        part = part.strip() # Removes white space from st & end
        if part :
            chunks.append({
                "source": document["source"],
                "chunk_id": chunk_id,
                "text": part,
            })
            chunk_id += 1

    return chunks


def create_chunks():
    documents = load_documents(os.getenv("KB_FOLDER"))
    chunks = []
    for doc in documents :
        chunks.extend(chunk_the_file(doc))
    return chunks


def test(user_query, chunks, top_k=3):
    logger.info('======= TEST RESULTS =======\n')
    logger.info(f"\nUser Query: {user_query}\n")

    results = search(user_query, chunks, top_k)

    for r in results:
        logger.info(f" {r['score']:.2f} - {r['source']} - {r['size'] } characters)")
        logger.info(f"   {r['text']}")

VECTOR_STORE = os.getenv('VECTOR_STORE')
def save_vector_store(chunks) :
    with open(VECTOR_STORE, 'w', encoding='utf-8') as f: 
        json.dump(chunks, f, indent=4)

def load_vector_store():
    with open(VECTOR_STORE, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_chunks() :
    if os.path.exists(VECTOR_STORE) and os.path.getsize(VECTOR_STORE) > 0 : 
        chunks = load_vector_store()
        logger.info(f"Loaded {len(chunks)} from the vector store file : {VECTOR_STORE}")
    else :
        chunks = create_chunks()
        chunks = add_embeddings(chunks)
        save_vector_store(chunks)
        logger.info(f"Created and Embeded {len(chunks)} and saved to file : {VECTOR_STORE}")

    return chunks

chunks = load_chunks()


# To search top_chunks for a query
def search(user_query, top_k=3) :
    query_embedding = get_embedding(user_query)
    results = []
    for chunk in chunks:
        score = calculate_cosine_similarity(query_embedding, chunk["vector_embedding"])
        results.append(
            {
                "score" : float(score),
                "source": chunk["source"],
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "size": len(chunk["text"])
            }
        )

    results.sort(key=lambda rec: rec["score"], reverse=True)
    return results[:top_k]



# print(f"We have embedded {len(chunks)} from our KB")

# user_query = "What are the benefits of maternity leave ?"
# test(user_query, chunks, 3)
