import json
from edgar import set_identity, Company
from config import USER_NAME, EMAIL, TICKERS, OUTPUT_DIR

set_identity(f"{USER_NAME} {EMAIL}")


def save_financials(ticker: str):
    filing = Company(ticker).get_filings(form="10-K").latest(1)
    fin = filing.obj().financials

    statements = {
        "income_statement": fin.income_statement(),
        "balance_sheet": fin.balance_sheet(),
        "cash_flow": fin.cash_flow_statement(),
    }

    out_dir = OUTPUT_DIR / ticker / "financials"
    out_dir.mkdir(parents=True, exist_ok=True)

    for name, stmt in statements.items():
        df = stmt.to_dataframe()
        df.to_csv(out_dir / f"{name}.csv", index=False)
        print(f"[financials] {ticker} {name}: {df.shape[0]} rows x {df.shape[1]} cols")

    meta = {
        "ticker": ticker,
        "form": "10-K",
        "filing_date": str(getattr(filing, "filing_date", "")),
        "period": str(getattr(filing, "period_of_report", "")),
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    for t in TICKERS:
        try:
            save_financials(t)
        except Exception as e:
            print(f"[error] {t}: {e}")