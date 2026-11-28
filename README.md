# Financial 10-K Extractor & Q&A

Ask questions about Apple, Microsoft and Alphabet 10-K filings and get
cited answers.

![App screenshot](docs/screenshot.png)

## How it works
1. **Download** 10-Ks from SEC EDGAR
2. **Parse** the filing HTML into Items (1, 1A, 7, 8...)
3. **Extract** financial statements from XBRL (not from text)
4. **Compute** margins, growth and tax rate in code (`ratios.py`)
5. **Index** filing text in Chroma, filtered by ticker
6. **Answer** with Gemini, citing the company and section

Design choices: numbers come from structured XBRL data; ratios are
computed in code instead of by the model; unanswerable questions return
"Not found in the filing."

## Setup
    pip install -r requirements.txt
    # .env: GEMINI_API_KEY=your-key
    python main.py && python save_financials.py && python index.py
    streamlit run app.py

## Evaluation
`python eval.py` runs 62 questions with known answers (current score: X/62).

## Limitations
Three companies, latest 10-K only, fiscal years differ by company, string-match
eval covers numbers but not narrative quality, free-tier model availability varies.