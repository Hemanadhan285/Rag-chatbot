# 📄 RAG Chatbot (Local, Free)

A Retrieval-Augmented Generation (RAG) chatbot that allows users to chat with PDF documents using **local models only** (no OpenAI API).

## 🔧 Tech Stack

### Backend
- FastAPI
- LangChain
- Chroma DB
- Sentence Transformers
- FLAN-T5 (Hugging Face)

### Frontend
- Next.js (React)
- Tailwind CSS

## 🚀 Features
- Upload PDFs
- Semantic search using embeddings
- Context-aware answers
- Source citations
- Fully local & free

## 🛠️ How to Run

### Backend
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload

### Frontend
cd frontend
npm install
npm run dev