import pandas as pd


def _row(df, label):
    m = df[df["label"] == label]
    return m.iloc[0] if len(m) else None


def income_ratios(df: pd.DataFrame, year_cols: list) -> str:
    """df: trimmed income statement with a 'label' column and year columns."""
    rev = _row(df, "Net sales") if _row(df, "Net sales") is not None else _row(df, "Revenue")
    gross = _row(df, "Gross margin")
    op = _row(df, "Operating income")
    pretax = (_row(df, "Income before provision for income taxes")
              if _row(df, "Income before provision for income taxes") is not None
              else _row(df, "Income before income taxes"))
    tax = _row(df, "Provision for income taxes")
    net = _row(df, "Net income")

    lines = ["metric," + ",".join(year_cols)]

    def add(name, num, den):
        if num is None or den is None:
            return
        vals = []
        for c in year_cols:
            try:
                vals.append(f"{float(num[c]) / float(den[c]) * 100:.2f}%")
            except Exception:
                vals.append("n/a")
        lines.append(f"{name}," + ",".join(vals))

    add("Gross margin %", gross, rev)
    add("Operating margin %", op, rev)
    add("Net margin %", net, rev)
    add("Effective tax rate % (provision / pre-tax income)", tax, pretax)
    return "\n".join(lines)