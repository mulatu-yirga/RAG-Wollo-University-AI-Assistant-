from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
CHROMA_DIR = BASE_DIR / "chroma_db"

COLLECTION_NAME = "wollo_university_knowledge_base"

CHAT_MODEL = "qwen3:4b"
EMBEDDING_MODEL = "nomic-embed-text"

OLLAMA_BASE_URL = "http://localhost:11434"

CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
RETRIEVER_K = 5

LLM_TEMPERATURE = 0.1