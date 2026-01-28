import torch
from sentence_transformers import SentenceTransformer
from PyPDF2 import PdfReader
import os
from .vector_store import add_embeddings

# Load model with memory optimization - force to CPU
device = 'cpu'  # Changed to CPU to save memory
model = SentenceTransformer("all-MiniLM-L6-v2", device=device, trust_remote_code=True)

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

def extract_text(file_path):
    if file_path.endswith(".pdf"):
        try:
            reader = PdfReader(file_path)
            return "\n".join([page.extract_text() for page in reader.pages if page.extract_text()])
        except Exception as e:
            print(f"Error reading PDF {file_path}: {e}")
            return ""
    else:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, "r", encoding="latin-1") as f:
                return f.read()

def chunk_text(text):
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunks.append(text[start:end])
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks

def ingest_document(file_path):
    try:
        text = extract_text(file_path)
        if not text.strip():
            print(f"Warning: No text extracted from {file_path}")
            return
        
        chunks = chunk_text(text)
        
        # Process embeddings in smaller batches to reduce memory usage
        batch_size = 5  # Reduced batch size to save memory
        all_embeddings = []
        
        for i in range(0, len(chunks), batch_size):
            batch_chunks = chunks[i:i+batch_size]
            batch_embeddings = model.encode(batch_chunks, show_progress_bar=False, convert_to_numpy=True)
            all_embeddings.extend(batch_embeddings)
        
        add_embeddings(all_embeddings, chunks)
        print(f"Successfully ingested {len(chunks)} chunks from {file_path}")
    except Exception as e:
        print(f"Error ingesting document {file_path}: {str(e)}")