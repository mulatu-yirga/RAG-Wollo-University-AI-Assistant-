from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

from config import (
    PROCESSED_DIR,
    CHROMA_DIR,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    OLLAMA_BASE_URL,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)


def load_documents():
    documents = []

    for file in PROCESSED_DIR.glob("*.txt"):
        loader = TextLoader(
            file_path=str(file),
            encoding="utf-8"
        )
        documents.extend(loader.load())

    return documents


def add_metadata(documents):
    for document in documents:
        source_path = document.metadata.get("source", "")
        file_name = Path(source_path).name

        document.metadata["document_name"] = file_name
        document.metadata["university"] = "Wollo University"
        document.metadata["language"] = "English"

        lowered = file_name.lower()

        if "admission" in lowered:
            document.metadata["category"] = "admissions"
        elif "calendar" in lowered:
            document.metadata["category"] = "academic_calendar"
        elif "library" in lowered:
            document.metadata["category"] = "library"
        elif "research" in lowered:
            document.metadata["category"] = "research"
        elif "student" in lowered:
            document.metadata["category"] = "student_affairs"
        else:
            document.metadata["category"] = "general"


def main():
    documents = load_documents()

    if not documents:
        raise SystemExit(
            "No documents found. Add extracted .txt files to data/processed."
        )

    add_metadata(documents)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = index

    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_BASE_URL
    )

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR)
    )

    print(f"Indexing {len(chunks)} chunks...")

    vector_store.add_documents(chunks)

    print("\nKnowledge base build complete.")
    print(f"Documents processed: {len(documents)}")
    print(f"Chunks indexed: {len(chunks)}")
    print(f"ChromaDB location: {CHROMA_DIR}")


if __name__ == "__main__":
    main()