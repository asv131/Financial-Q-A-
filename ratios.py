import pandas as pd


def _find(df, labels):
    for lbl in labels:
        m = df[df["label"] == lbl]
        if len(m):
            return m.iloc[0]
    return None


def income_ratios(df: pd.DataFrame, year_cols: list) -> str:
    rev = _find(df, ["Net sales", "Revenue", "Revenues", "Total revenue", "Total revenues"])
    cogs = _find(df, ["Cost of sales", "Cost of revenue", "Cost of revenues"])
    gross = _find(df, ["Gross margin", "Gross profit"])
    op = _find(df, ["Operating income", "Income from operations"])
    pretax = _find(df, ["Income before provision for income taxes",
                        "Income before income taxes"])
    tax = _find(df, ["Provision for income taxes"])
    net = _find(df, ["Net income"])

    lines = ["metric," + ",".join(year_cols)]

    def pct(name, fn):
        vals = []
        for c in year_cols:
            try:
                vals.append(f"{fn(c) * 100:.2f}%")
            except Exception:
                vals.append("n/a")
        if any(v != "n/a" for v in vals):
            lines.append(f"{name}," + ",".join(vals))

    if rev is not None:
        if gross is not None:
            pct("Gross margin %", lambda c: float(gross[c]) / float(rev[c]))
        elif cogs is not None:
            pct("Gross margin % (revenue - cost of revenue)",
                lambda c: (float(rev[c]) - float(cogs[c])) / float(rev[c]))
        if op is not None:
            pct("Operating margin %", lambda c: float(op[c]) / float(rev[c]))
        if net is not None:
            pct("Net margin %", lambda c: float(net[c]) / float(rev[c]))
    if tax is not None and pretax is not None:
        pct("Effective tax rate % (provision / pre-tax income)",
            lambda c: float(tax[c]) / float(pretax[c]))

    def growth(name, row):
        if row is None or len(year_cols) < 2:
            return
        vals = []
        for i in range(len(year_cols) - 1):
            try:
                vals.append(f"{(float(row[year_cols[i]]) / float(row[year_cols[i+1]]) - 1) * 100:.2f}%")
            except Exception:
                vals.append("n/a")
        vals.append("n/a")
        lines.append(f"{name}," + ",".join(vals))

    growth("Revenue growth % vs prior year", rev)
    growth("Net income growth % vs prior year", net)
    growth("Operating income growth % vs prior year", op)
    return "\n".join(lines)