import os
import shutil
from fastapi import FastAPI, UploadFile, File
from dotenv import load_dotenv
from .rag import load_pdf, ask_question
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "backend/data"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    load_pdf(file_path)
    return {"message": "PDF uploaded and indexed successfully"}


@app.post("/chat")
async def chat(question: str):
    answer = ask_question(question)
    return {"answer": answer}
