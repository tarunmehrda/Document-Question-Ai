import faiss
import numpy as np
import os
import pickle
import logging

INDEX_PATH = "data/faiss_index/index.faiss"
META_PATH = "data/faiss_index/metadata.pkl"

dimension = 384  # all-MiniLM-L6-v2 embedding size

# Create directory if it doesn't exist
os.makedirs(os.path.dirname(INDEX_PATH), exist_ok=True)

if os.path.exists(INDEX_PATH):
    index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, "rb") as f:
        metadata = pickle.load(f)
else:
    index = faiss.IndexFlatL2(dimension)
    metadata = []

def add_embeddings(vectors, texts):
    global metadata
    try:
        index.add(np.array(vectors).astype("float32"))
        metadata.extend(texts)
        faiss.write_index(index, INDEX_PATH)
        with open(META_PATH, "wb") as f:
            pickle.dump(metadata, f)
    except Exception as e:
        logging.error(f"Error adding embeddings: {e}")

def search(query_vector, k=5):
    if index.ntotal == 0:
        return []
    
    distances, indices = index.search(np.array([query_vector]).astype("float32"), k)
    results = [metadata[i] for i in indices[0] if i != -1 and i < len(metadata)]
    return results