"""Streamlit chat UI for the local Wikipedia RAG assistant."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st

from wikipedia_rag.rag import answer_question

st.set_page_config(page_title="Wikipedia RAG (local)", layout="wide")

st.title("Local Wikipedia RAG Assistant")
st.caption("Retrieval runs on Chroma; answers use your local Ollama model. No cloud LLM APIs.")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.subheader("Setup")
    st.markdown(
        """
1. Install [Ollama](https://ollama.com/) and run:  
   `ollama pull llama3.2`  
   `ollama pull nomic-embed-text`
2. `pip install -r requirements.txt`
3. `python scripts/ingest.py --reset`
        """
    )
    show_sources = st.checkbox("Show retrieved context", value=True)
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m["role"] == "assistant" and m.get("sources") and show_sources:
            with st.expander("Sources"):
                for s in m["sources"]:
                    st.markdown(f"- {s}")

prompt = st.chat_input("Ask about a famous person or place…")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving + generating locally…"):
            result = answer_question(prompt)
        st.markdown(result.answer)
        st.caption(f"Route: **{result.route}** (person / place / both heuristic)")
        if show_sources and result.sources:
            with st.expander("Sources"):
                for s in result.sources:
                    st.markdown(f"- {s}")

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result.answer,
            "sources": result.sources,
        }
    )
