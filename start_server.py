import os
import subprocess
import sys

def start_server():
    """Start the RAG API server with proper environment setup"""
    
    # Check if GROQ_API_KEY is set in environment
    if "GROQ_API_KEY" not in os.environ:
        print("❌ GROQ_API_KEY environment variable not set!")
        print("Please set it before running the server:")
        print("  Windows PowerShell: $env:GROQ_API_KEY='your_api_key'")
        print("  Windows Command Prompt: set GROQ_API_KEY=your_api_key")
        print("  Linux/Mac: export GROQ_API_KEY=your_api_key")
        return
    
    print("Starting RAG API Server...")
    print("API will be available at http://127.0.0.1:8000")
    print("Press Ctrl+C to stop the server")
    
    try:
        # Start the uvicorn server
        result = subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "app.main:app", 
            "--host", "127.0.0.1", 
            "--port", "8000", 
            "--reload"
        ], env=os.environ)
        
        if result.returncode != 0:
            print(f"Server exited with code: {result.returncode}")
    
    except KeyboardInterrupt:
        print("\nServer stopped by user.")
    except Exception as e:
        print(f"Error starting server: {e}")

if __name__ == "__main__":
    start_server()