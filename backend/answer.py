import re
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.llms import HuggingFacePipeline
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline

from .config import CHROMA_PATH, EMBED_MODEL, LLM_MODEL
from .retrieval import retrieve_docs, detect_question_type, is_numeric_question
from .rerank import rerank_docs
from .prompting import deduplicate_chunks, build_prompt


# =====================
# LOAD MODELS ONCE
# =====================
embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)

vector_db = Chroma(
    persist_directory=CHROMA_PATH,
    embedding_function=embeddings
)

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
# HELPERS
# =====================
def clean_answer(text: str) -> str:
    text = text.replace("\n", " ").strip()
    words = text.split()

    cleaned = []
    for w in words:
        if not cleaned or w != cleaned[-1]:
            cleaned.append(w)

    return " ".join(cleaned)[:800]


def extract_numeric_answer(context: str, question: str):
    q = question.lower()

    for line in context.splitlines():
        line_lower = line.lower()

        if "growth rate" in q and "growth rate" in line_lower:
            return line.strip()

        if "user satisfaction" in q and "user satisfaction" in line_lower:
            return line.strip()

        if "market size" in q and "market size" in line_lower:
            return line.strip()

    return None


def definition_exists(context: str) -> bool:
    keywords = [" is ", " refers to ", " defined as ", " means "]
    return any(k in context.lower() for k in keywords)


# =====================
# MAIN ENTRY
# =====================
def ask_question(question: str):
    docs = retrieve_docs(vector_db, question)
    docs = rerank_docs(docs)

    if not docs:
        return {"answer": "I don't know.", "sources": []}

    unique_chunks = deduplicate_chunks(docs)

    if not unique_chunks:
        return {"answer": "I don't know.", "sources": []}

    context = "\n\n".join(unique_chunks)

    sources = sorted({
        f"Page {doc.metadata.get('page', 0) + 1}"
        for doc in docs
    })

    # =====================
    # NUMERIC EXTRACTION (SAFE FAST-PATH)
    # =====================
    if is_numeric_question(question):
        extracted = extract_numeric_answer(context, question)
        if extracted and re.search(r"\d", extracted):
            return {
                "answer": extracted,
                "sources": sources
            }

    # =====================
    # DEFINITION CHECK
    # =====================
    if question.lower().startswith(("what is", "define")):
        if not definition_exists(context):
            return {
                "answer": "The document does not define this concept.",
                "sources": sources
            }

    # =====================
    # NORMAL LLM FLOW
    # =====================
    q_type = detect_question_type(question)
    prompt = build_prompt(context, question, q_type)

    response = llm.invoke(prompt)
    response = clean_answer(response)

    if len(response) < 10:
        response = "I don't know."

    return {
        "answer": response,
        "sources": sources
    }
