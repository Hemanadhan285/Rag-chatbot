import os
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import HuggingFacePipeline

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline

load_dotenv()

# =====================
# ENV CONFIG
# =====================
CHROMA_PATH = os.getenv("CHROMA_PATH")
EMBED_MODEL = os.getenv("EMBED_MODEL")
LLM_MODEL = os.getenv("LLM_MODEL")

# =====================
# EMBEDDINGS (LOAD ONCE)
# =====================
embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

# =====================
# VECTOR DB (PERSISTENT)
# =====================
vector_db = Chroma(
    persist_directory=CHROMA_PATH,
    embedding_function=embeddings
)

# =====================
# LLM (LOAD ONCE)
# =====================
tokenizer = AutoTokenizer.from_pretrained(LLM_MODEL)
model = AutoModelForSeq2SeqLM.from_pretrained(LLM_MODEL)

pipe = pipeline(
    "text2text-generation",
    model=model,
    tokenizer=tokenizer,
    max_new_tokens=200,
    temperature=0.3
)

llm = HuggingFacePipeline(pipeline=pipe)


# =====================
# PDF INGESTION
# =====================
def load_pdf(pdf_path: str):
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)
    vector_db.add_documents(chunks)


# =====================
# CLEAN + DEDUPLICATE CONTEXT
# =====================
def _deduplicate_chunks(docs):
    seen = set()
    unique = []

    for doc in docs:
        text = doc.page_content.strip()
        key = text[:120]  # fingerprint
        if key not in seen:
            seen.add(key)
            unique.append(text)

    return unique


# =====================
# POST-PROCESS ANSWER
# =====================
def _clean_answer(text: str) -> str:
    text = text.replace("\n", " ").strip()
    words = text.split()

    # Remove character-level repetition
    cleaned_words = []
    for w in words:
        if len(cleaned_words) == 0 or w != cleaned_words[-1]:
            cleaned_words.append(w)

    result = " ".join(cleaned_words)

    # Hard stop if model starts looping
    return result[:800]


# =====================
# QUESTION ANSWERING
# =====================
def ask_question(question: str):
    # Better retrieval (diversity + relevance)
    docs = vector_db.max_marginal_relevance_search(
        question,
        k=3,
        fetch_k=12
    )

    if not docs:
        return {
            "answer": "I don't know.",
            "sources": []
        }

    unique_chunks = _deduplicate_chunks(docs)

    if not unique_chunks:
        return {
            "answer": "I don't know.",
            "sources": []
        }

    context = "\n\n".join(unique_chunks)

    sources = sorted({
        f"Page {doc.metadata.get('page', 0) + 1}"
        for doc in docs
    })

    prompt = f"""
You are a document-based assistant.

STRICT RULES:
- DO NOT copy sentences verbatim
- Summarize and rewrite in your own words
- Remove repetition
- Use ONLY the context
- If the answer is missing, say "I don't know"

Context:
{context}

Question:
{question}

Answer (concise, rewritten, no repetition):
"""

    response = llm.invoke(prompt)
    response = _clean_answer(response)

    if len(response) < 10:
        response = "I don't know."

    return {
        "answer": response,
        "sources": sources
    }
