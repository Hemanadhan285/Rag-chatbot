
import re
def detect_question_type(question: str) -> str:
    q = question.lower()
    if q.startswith("summarize"):
        return "summary"
    if "compare" in q or "difference" in q:
        return "comparison"
    if q.startswith("why") or q.startswith("how"):
        return "explanation"
    return "factual"


def retrieve_docs(vector_db, question: str):
    q_type = detect_question_type(question)
    

    if q_type in ["summary", "comparison"]:
        k = 5
        fetch_k = 15
    else:
        k = 3
        fetch_k = 10

    return vector_db.max_marginal_relevance_search(
        question,
        k=k,
        fetch_k=fetch_k
    )



def detect_question_type(question: str) -> str:
    q = question.lower()
    if q.startswith("summarize"):
        return "summary"
    if "compare" in q or "difference" in q:
        return "comparison"
    if q.startswith("why") or q.startswith("how"):
        return "explanation"
    return "factual"


def is_numeric_question(question: str) -> bool:
    return bool(
        re.search(
            r"\b(rate|percentage|percent|value|amount|size|growth)\b",
            question.lower()
        )
    )
