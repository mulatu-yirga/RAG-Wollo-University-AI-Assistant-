from langchain_chroma import Chroma
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from config import (
    CHROMA_DIR,
    COLLECTION_NAME,
    CHAT_MODEL,
    EMBEDDING_MODEL,
    OLLAMA_BASE_URL,
    RETRIEVER_K,
    LLM_TEMPERATURE
)
llm = ChatOllama(
    model=CHAT_MODEL,
    base_url=OLLAMA_BASE_URL,
    temperature=LLM_TEMPERATURE
)

SYSTEM_PROMPT = """
You are the official AI assistant for Wollo University.

Answer user questions using ONLY the Wollo University context provided below.

Strict rules:
1. Use only facts found in the context.
2. If the context does not contain the answer, reply:
   "I could not find this information in the available Wollo University documents."
3. Never invent policies, deadlines, fees, contacts, requirements, or procedures.
4. Clearly distinguish between facts from documents and general explanations.
5. Include a short "Sources" section listing the document names used.
6. Write clearly, respectfully, and professionally.
"""

USER_PROMPT = """
Wollo University context:
{context}

User question:
{question}
"""


def format_documents(documents):
    formatted = []

    for index, document in enumerate(documents, start=1):
        source = document.metadata.get("document_name", "Unknown document")
        category = document.metadata.get("category", "general")

        formatted.append(
            f"[Source {index}]\n"
            f"Document: {source}\n"
            f"Category: {category}\n"
            f"Content:\n{document.page_content}"
        )

    return "\n\n".join(formatted)


def get_retriever():
    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_BASE_URL
    )

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR)
    )

    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": RETRIEVER_K}
    )


def get_rag_chain():
    retriever = get_retriever()

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", USER_PROMPT)
        ]
    )

    llm = ChatOllama(
        model=CHAT_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=LLM_TEMPERATURE
    )

    rag_chain = (
        {
            "context": retriever | format_documents,
            "question": RunnablePassthrough()
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    return rag_chain, retriever