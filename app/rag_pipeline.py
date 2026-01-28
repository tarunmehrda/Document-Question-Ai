import torch
from sentence_transformers import SentenceTransformer
from .vector_store import search
from groq import Groq
import os

# Get API key from environment variable, with fallback to avoid runtime errors
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY environment variable is required. Set it before running the application.")

client = Groq(api_key=api_key)

# Use CPU to save memory and optimize memory usage
device = 'cpu'  # Changed from dynamic detection to CPU to save memory
embed_model = SentenceTransformer("all-MiniLM-L6-v2", device=device, trust_remote_code=True)

def generate_answer(question: str):
    try:
        query_vector = embed_model.encode([question])[0]  # Encode as a batch to be more efficient
        retrieved_chunks = search(query_vector, k=5)

        # Handle case when no chunks are retrieved
        if not retrieved_chunks:
            return "I don't know. No relevant documents found in the knowledge base.", []

        context = "\n\n".join(retrieved_chunks)

        prompt = f"""
Answer the question using ONLY the context below.
If the answer is not present, say "I don't know."

Context:
{context}

Question: {question}
Answer:
"""

        # Using currently supported models with fallback chain
        # Primary: llama-3.1-8b-instant (latest)
        # Secondary: llama3-8b-8192 (stable)
        # Tertiary: mixtral-8x7b-32768 (alternative)
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",  # Updated to currently supported model
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
            )
        except Exception as primary_error:
            print(f"Primary model failed: {str(primary_error)}")
            # Fallback to alternative supported models
            try:
                response = client.chat.completions.create(
                    model="llama3-8b-8192",  # Fallback model
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.2,
                )
            except Exception as secondary_error:
                print(f"Secondary model failed: {str(secondary_error)}")
                # Final fallback to another supported model
                response = client.chat.completions.create(
                    model="mixtral-8x7b-32768",  # Another supported option
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.2,
                )

        return response.choices[0].message.content, retrieved_chunks
    except Exception as e:
        print(f"Error in generate_answer: {str(e)}")
        return f"An error occurred while processing your question: {str(e)}", []