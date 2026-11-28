import streamlit as st
from qa import ask_with_sources

st.set_page_config(page_title="10-K Q&A", layout="wide")
st.title("Financial 10-K Q&A")
st.caption("Apple, Microsoft and Alphabet. Answers cite the filing; not financial advice.")

question = st.text_input("Ask a question",
                         placeholder="What was Microsoft's operating margin in fiscal 2026?")

if question:
    with st.spinner("Reading the filings..."):
        answer, sources = ask_with_sources(question)

    left, right = st.columns([3, 2])
    with left:
        st.subheader("Answer")
        st.markdown(answer)
    with right:
        st.subheader("Sources retrieved")
        if not sources:
            st.write("None.")
        for s in sources:
            with st.expander(f"{s['ticker']} Item {s['item']}"):
                st.write(s["text"][:1500])