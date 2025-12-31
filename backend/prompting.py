def deduplicate_chunks(docs):
    seen = set()
    unique = []

    for doc in docs:
        text = doc.page_content.strip()
        key = text[:120]
        if key not in seen:
            seen.add(key)
            unique.append(text)

    return unique

def build_prompt(context: str, question: str, q_type: str) -> str:
    if q_type == "summary":
        instruction = "Summarize the information clearly."
    elif q_type == "comparison":
        instruction = "Compare the items clearly."
    elif q_type == "explanation":
        instruction = "Explain clearly and concisely."
    else:
        instruction = "Answer directly and precisely."

    return f"""
You are a document-based assistant.

RULES:
- Use ONLY the context
- Do NOT copy sentences verbatim
- Remove repetition
- If missing, say "I don't know"

Task:
{instruction}

Context:
{context}

Question:
{question}

Answer:
"""
