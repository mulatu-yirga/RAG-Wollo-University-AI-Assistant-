import streamlit as st

from rag_engine import get_rag_chain

st.set_page_config(
    page_title="Wollo University AI Assistant",
    page_icon="🎓",
    layout="centered"
)

st.title("🎓 Wollo University AI Assistant")
st.caption(
    "Ask questions about approved Wollo University academic, admission, "
    "registration, library, research, and student-service documents."
)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "rag_chain" not in st.session_state:
    st.session_state.rag_chain, st.session_state.retriever = get_rag_chain()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask a question about Wollo University")

if question:
    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching Wollo University documents..."):
            retrieved = st.session_state.retriever.invoke(question)
            answer = st.session_state.rag_chain.invoke(question)

            sources = sorted(
                {
                    document.metadata.get(
                        "document_name",
                        "Unknown document"
                    )
                    for document in retrieved
                }
            )

            source_section = "\n\n**Sources:**\n" + "\n".join(
                f"- {source}" for source in sources
            )

            response = answer + source_section
            st.markdown(response)

    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )