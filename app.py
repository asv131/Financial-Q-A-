import streamlit as st
from qa import ask_with_sources, key_metrics

st.set_page_config(page_title="10-K Intelligence | SEC Filing Q&A", page_icon="📊",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
.stAppDeployButton { display: none !important; }
#MainMenu { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 920px; padding-top: 2rem; padding-bottom: 5rem; }
div[data-testid="stSidebar"] div[data-testid="stMetric"] {
    background-color: rgba(128,128,128,0.08);
    border: 1px solid rgba(128,128,128,0.25);
    border-radius: 10px; padding: 12px 14px;
}
div[data-testid="stChatMessage"] {
    background-color: rgba(128,128,128,0.06);
    border: 1px solid rgba(128,128,128,0.2);
    border-radius: 12px; padding: 1.1rem 1.25rem; margin-bottom: 0.85rem;
}
div[data-testid="stPills"] button { border-radius: 999px !important; font-size: 0.85rem !important; }
</style>
""", unsafe_allow_html=True)

NAMES = {"AAPL": "Apple (AAPL)", "MSFT": "Microsoft (MSFT)", "GOOGL": "Alphabet (GOOGL)"}
PROMPTS = [
    "What was Apple's operating margin in fiscal 2026?",
    "Compare Microsoft and Alphabet R&D expenses",
    "Summarize the key risk factors in Microsoft's 10-K",
]

if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending" not in st.session_state:
    st.session_state.pending = None


def pick_prompt():
    st.session_state.pending = st.session_state.pill
    st.session_state.pill = None


def show_sources(sources):
    if sources:
        with st.expander(f"📄 Sources ({len(sources)} passages)"):
            for s in sources:
                st.markdown(f"**{s['ticker']} Item {s['item']}**")
                st.caption(s["text"][:700] + ("..." if len(s["text"]) > 700 else ""))


# ---------- sidebar (live data from your filings) ----------
with st.sidebar:
    st.markdown("### 📊 10-K Intelligence")
    st.caption("Grounded in SEC 10-K filings with cited sources. *Not financial advice.*")
    st.divider()
    st.markdown("**Company Snapshot**")
    ticker = st.selectbox("Company", list(NAMES), index=1,
                          format_func=lambda t: NAMES[t], label_visibility="collapsed")
    try:
        m = key_metrics(ticker)
        st.caption(f"🗓️ FY ended {m['period']} (USD millions)")
        for label in ("Revenue", "Operating income", "Net income"):
            if m[label]:
                cur, prev = m[label]
                st.metric(label, f"${cur:,.0f}M", f"{(cur / prev - 1) * 100:+.1f}% YoY")
    except Exception as e:
        st.warning(f"Snapshot unavailable: {e}")
    st.divider()
    if st.button("🗑️ Clear chat history", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ---------- header ----------
st.markdown("""
<div style="margin-bottom: 1.25rem;">
  <span style="background:#CCFBF1; color:#0F766E; padding:4px 10px; border-radius:999px;
        font-size:0.78rem; font-weight:600;">SEC EDGAR FILINGS</span>
  <h1 style="margin:0.4rem 0 0.2rem 0; font-size:2rem; font-weight:750;">
      Ask about Apple, Microsoft & Alphabet</h1>
  <p style="opacity:0.7; font-size:0.98rem; margin:0;">
      Margins, growth, cash flow and risk factors, straight from the 10-Ks.</p>
</div>
""", unsafe_allow_html=True)

st.pills("Quick prompts", PROMPTS, key="pill", on_change=pick_prompt,
         label_visibility="collapsed")

# ---------- chat ----------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🧑‍💼" if msg["role"] == "user" else "🏛️"):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            show_sources(msg.get("sources"))

typed = st.chat_input("Ask a question about a 10-K filing...")
query = typed or st.session_state.pending
st.session_state.pending = None

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user", avatar="🧑‍💼"):
        st.markdown(query)
    with st.chat_message("assistant", avatar="🏛️"):
        with st.spinner("Reading the filings..."):
            try:
                answer, sources = ask_with_sources(query)
            except Exception as e:
                answer, sources = f"Something went wrong: {e}", []
        st.markdown(answer)
        show_sources(sources)
    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "sources": sources})