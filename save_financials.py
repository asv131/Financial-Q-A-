import json
from edgar import set_identity, Company
from config import USER_NAME, EMAIL, TICKER, OUTPUT_DIR

set_identity(f"{USER_NAME} {EMAIL}")

filing = Company(TICKER).get_filings(form="10-K").latest(1)
fin = filing.obj().financials

statements = {
    "income_statement": fin.income_statement(),
    "balance_sheet": fin.balance_sheet(),
    "cash_flow": fin.cash_flow_statement(),
}

out_dir = OUTPUT_DIR / TICKER / "financials"
out_dir.mkdir(parents=True, exist_ok=True)

for name, stmt in statements.items():
    df = stmt.to_dataframe()
    df.to_csv(out_dir / f"{name}.csv", index=False)
    print(f"[financials] {name}: {df.shape[0]} rows x {df.shape[1]} cols")

meta = {"ticker": TICKER, "form": "10-K", "units": "USD millions (shares in thousands)"}
(out_dir / "meta.json").write_text(json.dumps(meta, indent=2))