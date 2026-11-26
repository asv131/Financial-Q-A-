# Financial 10-K Extractor & Q&A

Downloads a company's SEC 10-K, extracts its financial statements, and
answers questions with citations to the filing.

## How it works
EDGAR download → HTML section parsing (Items 1, 1A, 7, 8) → XBRL financial
statements → Chroma vector index → Gemini answers with citations.

- Numbers come from structured XBRL data, not from reading text.
- Narrative questions use retrieved filing sections.
- Questions the filing can't answer return "Not found in the filing."

## Setup
    pip install -r requirements.txt
    # create .env containing: GEMINI_API_KEY=your-key

## Run
    python download.py          # fetch the 10-K
    python main.py              # extract HTML and split sections
    python save_financials.py   # save statements from XBRL
    python index.py             # build the vector index
    python qa.py                # ask questions

## Evaluation
`python eval.py` runs questions with known answers (currently 9/9).

## Limitations
One company so far, statements trimmed to three fiscal years, and the free
Gemini tier can return 503 errors (handled with retries and fallback models).