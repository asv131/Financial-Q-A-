from dotenv import load_dotenv
load_dotenv(override=True)

import time
import chromadb
import pandas as pd
from google import genai
from config import BASE_DIR, OUTPUT_DIR, TICKERS
from ratios import income_ratios

client = chromadb.PersistentClient(path=str(BASE_DIR / "db"))
col = client.get_collection("filings")
llm = genai.Client()           # reads GEMINI_API_KEY from .env

MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.7-flash"]

SYSTEM = """You answer questions about companies' 10-K filings.
Use ONLY the provided context. Cite sources with the company, like [AAPL Income Statement] or [MSFT Item 1A].
For numbers, use the financial statements and state the unit (USD millions unless noted).
Each company has its own fiscal year end. The statement column headers give the period end date; state it when answering, and never assume "fiscal 2026" means the same period for different companies.
The income statement section is followed by a computed_ratios table (margins and effective tax rate calculated in code). Use those values when they answer the question.
When a question asks for a ratio or percentage, calculate it from the financial statement
figures and show the calculation. Prefer these exact figures over rounded percentages
quoted in the filing text. You may mention the filing's rounded figure as a cross-check.
Ratios such as margins, growth rates and effective tax rate (provision for income taxes divided by income before income taxes) are not stated line items. Compute them from the statement figures instead of saying "Not found".
If the answer is not in the context, say "Not found in the filing."
Do arithmetic carefully and show the calculation."""

ALIASES = {
    "AAPL": ["apple", "aapl", "iphone"],
    "MSFT": ["microsoft", "msft", "azure"],
    "GOOGL": ["google", "alphabet", "googl", "youtube"],
}


def detect_tickers(question: str) -> list:
    q = question.lower()
    return [t for t, names in ALIASES.items() if any(n in q for n in names)]


def load_financials(ticker: str) -> str:
    fin_dir = OUTPUT_DIR / ticker / "financials"
    parts = []
    for name in ["income_statement", "balance_sheet", "cash_flow"]:
        f = fin_dir / f"{name}.csv"
        if not f.exists():
            continue
        df = pd.read_csv(f)

        if "dimension" in df.columns:
            df = df[df["dimension"] != True]
        if "abstract" in df.columns:
            df = df[df["abstract"] != True]

        if name == "balance_sheet":
            seen, new = {}, []
            for lbl in df["label"]:
                seen[lbl] = seen.get(lbl, 0) + 1
                new.append(lbl if seen[lbl] == 1 else f"{lbl} (non-current)")
            df = df.copy()
            df["label"] = new

        year_cols = [c for c in df.columns if "(FY)" in str(c) or str(c)[:2] == "20"]
        df = df[["label"] + year_cols].copy()

        for c in year_cols:
            s = pd.to_numeric(df[c], errors="coerce")
            df[c] = s.where(s.abs() < 1_000_000, s / 1_000_000).round(2)

        extra = ""
        if name == "income_statement":
            extra = "\n## computed_ratios (calculated in code)\n" + income_ratios(df, year_cols)

        parts.append(
            f"## {name} (USD millions unless noted)\n"
            f"{df.to_csv(index=False)}{extra}"
        )
    return "\n\n".join(parts)


def generate(context: str, question: str) -> str:
    for model in MODELS:
        for attempt in range(3):
            try:
                resp = llm.models.generate_content(
                    model=model,
                    contents=f"{context}\n\nQuestion: {question}",
                    config={"system_instruction": SYSTEM},
                )
                return resp.text
            except Exception as e:
                if "503" in str(e) or "429" in str(e):
                    wait = 2 ** attempt * 3
                    print(f"[retry] {model} busy, waiting {wait}s...")
                    time.sleep(wait)
                else:
                    raise
        print(f"[fallback] {model} failed, trying next model")
    return "All models are busy. Please try again later."


def ask(question: str, k: int = 5) -> str:
    tickers = detect_tickers(question)
    if not tickers:
        return ("Which company do you mean? I have filings for: "
                + ", ".join(TICKERS) + ".")

    ctx_parts = []
    for t in tickers:
        hits = col.query(query_texts=[question], n_results=k,
                         where={"ticker": t})
        text_ctx = "\n\n".join(
            f"[{t} Item {m['item']}]\n{d}"
            for d, m in zip(hits["documents"][0], hits["metadatas"][0])
        )
        ctx_parts.append(
            f"# {t} financial statements\n{load_financials(t)}\n\n"
            f"# {t} filing text\n{text_ctx}"
        )
    return generate("\n\n".join(ctx_parts), question)

def ask_with_sources(question: str, k: int = 5):
    tickers = detect_tickers(question)
    if not tickers:
        return ("Which company do you mean? I have filings for: "
                + ", ".join(TICKERS) + ".", [])

    ctx_parts, sources = [], []
    for t in tickers:
        hits = col.query(query_texts=[question], n_results=k,
                         where={"ticker": t})
        docs, metas = hits["documents"][0], hits["metadatas"][0]
        for d, m in zip(docs, metas):
            sources.append({"ticker": t, "item": m["item"], "text": d})
        text_ctx = "\n\n".join(
            f"[{t} Item {m['item']}]\n{d}" for d, m in zip(docs, metas)
        )
        ctx_parts.append(
            f"# {t} financial statements\n{load_financials(t)}\n\n"
            f"# {t} filing text\n{text_ctx}"
        )
    return generate("\n\n".join(ctx_parts), question), sources

def key_metrics(ticker: str) -> dict:
    df = pd.read_csv(OUTPUT_DIR / ticker / "financials" / "income_statement.csv")
    if "dimension" in df.columns:
        df = df[df["dimension"] != True]
    cols = [c for c in df.columns if "(FY)" in str(c)]
    cur, prev = cols[0], cols[1]

    def get(labels):
        for lbl in labels:
            m = df[df["label"] == lbl]
            if len(m):
                return float(m.iloc[0][cur]) / 1e6, float(m.iloc[0][prev]) / 1e6
        return None

    return {
        "period": cur.replace(" (FY)", ""),
        "Revenue": get(["Net sales", "Revenue", "Revenues"]),
        "Operating income": get(["Operating income", "Income from operations"]),
        "Net income": get(["Net income"]),
    }

if __name__ == "__main__":
    while True:
        q = input("\nQuestion (or 'quit'): ").strip()
        if q.lower() == "quit":
            break
        print("\n" + ask(q))