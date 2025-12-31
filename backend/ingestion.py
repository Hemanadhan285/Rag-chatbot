from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def ingest_pdf(pdf_path: str, vector_db):
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    # 🔒 SAFETY CHECK 1: No pages loaded
    if not documents:
        raise ValueError("No pages found in PDF")

    # 🔒 SAFETY CHECK 2: Remove empty pages
    documents = [
        doc for doc in documents
        if doc.page_content and doc.page_content.strip()
    ]

    if not documents:
        raise ValueError("PDF contains no extractable text (possibly scanned)")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=150
    )

    chunks = splitter.split_documents(documents)

    # 🔒 SAFETY CHECK 3: No chunks created
    if not chunks:
        raise ValueError("Text split into zero chunks")

    vector_db.add_documents(chunks)
