from rag_engine import get_rag_chain


def main():
    rag_chain, retriever = get_rag_chain()

    print("=" * 70)
    print("WOLLO UNIVERSITY LOCAL RAG ASSISTANT")
    print("=" * 70)
    print("Type a question, or type 'exit' to quit.\n")

    while True:
        question = input("\nQuestion: ").strip()

        if question.lower() in ("exit", "quit"):
            print("Goodbye.")
            break

        if not question:
            continue

        print("\nRetrieving relevant Wollo University documents...\n")

        retrieved_documents = retriever.invoke(question)

        print("Retrieved sources:")
        for document in retrieved_documents:
            print(
                f"- {document.metadata.get('document_name', 'Unknown')} "
                f"[{document.metadata.get('category', 'general')}]"
            )

        print("\nGenerating answer...\n")

        answer = rag_chain.invoke(question)

        print("Answer:")
        print(answer)
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()