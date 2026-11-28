# Financial 10-K Extractor & Q&A

Ask questions about Apple, Microsoft and Alphabet 10-K filings and get
cited answers. Numbers come from structured XBRL data, not from text.

![App screenshot](docs/screenshot.png)

## How it works
1. **Download** each company's latest 10-K from SEC EDGAR
2. **Parse** the filing HTML into Items (1, 1A, 7, 8, ...)
3. **Extract** the income statement, balance sheet and cash flow from XBRL
4. **Compute** margins, growth rates and effective tax rate in code (`ratios.py`)
5. **Index** the filing text in Chroma, filterable by ticker
6. **Answer** with Gemini, citing the company and section

Design choices:
- Financial figures come from XBRL, so the model reads numbers instead of parsing tables.
- Ratios are calculated in code, because the model sometimes refused to divide or rounded inconsistently.
- Company names in the question select which filings are searched. Each company's fiscal year end is stated in the answer.
- Questions the filing can't answer return "Not found in the filing."

## Project structure
| File | Purpose |
|---|---|
| `download.py`, `extract_html.py`, `parse_sections.py` | Fetch the 10-K and split it into Items |
| `save_financials.py` | Save XBRL statements as CSV |
| `ratios.py` | Margins, growth and tax rate computed in code |
| `chunk.py`, `index.py` | Chunk sections and build the Chroma index |
| `qa.py` | Company detection, retrieval and answering |
| `app.py` | Streamlit chat UI |
| `eval.py`, `eval_questions.json` | Evaluation set and runner |

## Setup
Requires Python 3.12.

    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt

Create a `.env` file in the project folder:

    GEMINI_API_KEY=your-key

Build the data, then run the app:

    python main.py && python save_financials.py && python index.py
    streamlit run app.py

Edit `config.py` to set your name and email (the SEC requires them) and the tickers.

## Evaluation
`python eval.py` runs 62 questions with known answers: numeric lookups,
ratios, growth, multi-company comparisons and "not found" traps.
Current score: **__/62**.

## Limitations
- Three companies and only the latest 10-K for each; no multi-year filings.
- Fiscal years differ (Apple ends Sep 2026, Microsoft Jun 2026, Alphabet Dec 2025).
- The eval uses string matching, so it checks numbers but not narrative quality.
- No conversation memory: each question is answered independently.
- Runs on a free-tier Gemini model, so availability varies (retries and fallback models are built in).
- Not financial advice.