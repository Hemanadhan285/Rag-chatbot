import os
import shutil
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from .ingestion import ingest_pdf
from .answer import ask_question, vector_db

load_dotenv()

app = FastAPI()

# =====================
# CORS
# =====================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================
# UPLOAD CONFIG
# =====================
UPLOAD_DIR = "backend/data"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# =====================
# PDF UPLOAD ENDPOINT
# =====================
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        ingest_pdf(file_path, vector_db)
    except ValueError as e:
        return {
            "error": str(e),
            "filename": file.filename
        }

    return {
        "message": "PDF uploaded and indexed successfully",
        "filename": file.filename
    }
# =====================
# CHAT ENDPOINT
# =====================


@app.post("/chat")
async def chat(question: str):
    return ask_question(question)
