import streamlit as st
from rag_engine import clone_and_index_repo, ask_codebase

st.set_page_config(page_title="Codebase & Docs RAG Assistant", page_icon="💻", layout="wide")
st.title("💻 Codebase & Documentation Assistant")
st.caption("Paste any public GitHub repository URL to index its code and ask technical questions.")

with st.sidebar:
    st.header("1. Index a Repository")
    repo_url = st.text_input("GitHub Repository URL", placeholder="https://github.com")
    if st.button("Index Codebase", type="primary"):
        if repo_url:
            with st.spinner("Cloning and indexing files..."):
                try:
                    num_chunks, collection_name = clone_and_index_repo(repo_url)
                    st.session_state["collection_name"] = collection_name
                    st.session_state.messages = []
                    st.success(f"Indexed {num_chunks} code chunks successfully!")
                except Exception as e:
                    st.error(f"Error indexing repo: {e}")
        else:
            st.warning("Please enter a valid GitHub URL.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask about architecture, setup, functions, or APIs..."):
    if "collection_name" not in st.session_state:
        st.warning("Please index a GitHub repository in the sidebar first!")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Searching codebase..."):
                answer, sources = ask_codebase(prompt, st.session_state["collection_name"])
                source_text = "\n\n**Sources:** " + ", ".join([f"`{s}`" for s in sources])
                full_response = answer + source_text
                st.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
