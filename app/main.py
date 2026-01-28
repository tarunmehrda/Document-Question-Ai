from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
import os
from .ingestion import ingest_document
from .rag_pipeline import generate_answer
from .schemas import QuestionRequest, AnswerResponse

UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="RAG QA API")

@app.post("/upload")
async def upload_document(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.filename.endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF and TXT supported")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())

    background_tasks.add_task(ingest_document, file_path)

    return {"message": "Document uploaded and processing started."}

@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request_body: QuestionRequest):
    try:
        answer, sources = generate_answer(request_body.question)
        return AnswerResponse(answer=answer, sources=sources)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")