import re
from pathlib import Path
from config import FILINGS_DIR


def latest_filing_folder(ticker: str) -> Path:
    base = FILINGS_DIR / "sec-edgar-filings" / ticker / "10-K"
    folders = sorted(p for p in base.iterdir() if p.is_dir())
    return folders[-1]   # the accession number includes the year, so last = newest


def extract_main_html(ticker: str) -> Path:
    folder = latest_filing_folder(ticker)
    print("[extract] reading:", folder)

    raw = (folder / "full-submission.txt").read_text(errors="ignore")
    docs = re.findall(r"<DOCUMENT>(.*?)</DOCUMENT>", raw, flags=re.DOTALL)
    print("[extract] documents found:", len(docs))

    for d in docs:
        t = re.search(r"<TYPE>(\S+)", d)
        print("   -", t.group(1) if t else None, len(d))

    main = next(d for d in docs if re.search(r"<TYPE>10-K\b", d))
    html = main.split("<TEXT>", 1)[1].rsplit("</TEXT>", 1)[0]

    out = folder / "main-10k.html"
    out.write_text(html, encoding="utf-8")
    print("[extract] saved:", out, f"({len(html):,} chars)")
    return out


if __name__ == "__main__":
    from config import TICKER
    extract_main_html(TICKER)