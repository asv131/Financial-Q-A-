from dotenv import load_dotenv
load_dotenv(override=True)

import time
import chromadb
import pandas as pd
from google import genai
from config import BASE_DIR, OUTPUT_DIR, TICKER

client = chromadb.PersistentClient(path=str(BASE_DIR / "db"))
col = client.get_collection("filings")
llm = genai.Client()           # reads GEMINI_API_KEY from .env

MODELS = ["gemini-3.5-flash-lite", "<second model that printed OK>"]

SYSTEM = """You answer questions about a company's 10-K filing.
Use ONLY the provided context. Cite sources like [Item 1A] or [Income Statement].
For numbers, use the financial statements and state the unit (USD millions unless noted).
When a question asks for a ratio or percentage, calculate it from the financial statement
figures and show the calculation. Prefer these exact figures over rounded percentages
quoted in the filing text. You may mention the filing's rounded figure as a cross-check.
If the answer is not in the context, say "Not found in the filing."
Do arithmetic carefully and show the calculation."""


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

        parts.append(
            f"## {name} (USD millions; shares in millions; EPS in USD per share)\n"
            f"{df.to_csv(index=False)}"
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
    hits = col.query(query_texts=[question], n_results=k,
                     where={"ticker": TICKER})
    text_ctx = "\n\n".join(
        f"[Item {m['item']}]\n{d}"
        for d, m in zip(hits["documents"][0], hits["metadatas"][0])
    )
    context = f"# Financial statements\n{load_financials(TICKER)}\n\n# Filing text\n{text_ctx}"
    return generate(context, question)


if __name__ == "__main__":
    while True:
        q = input("\nQuestion (or 'quit'): ").strip()
        if q.lower() == "quit":
            break
        print("\n" + ask(q))