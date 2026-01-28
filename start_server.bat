@echo off
echo Starting RAG API Server...

REM Set the GROQ API key (replace with your actual key)
set GROQ_API_KEY=your_actual_groq_api_key_here

REM Start the server
echo API key set. Starting server on http://127.0.0.1:8000
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

pause