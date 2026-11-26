import re
from config import OUTPUT_DIR

MAX_CHARS = 1500
OVERLAP = 200
SKIP_BELOW = 300   # skip tiny items like "None" / "Not applicable"


def split_text(text: str):
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, cur = [], ""
    for p in paras:
        if cur and len(cur) + len(p) > MAX_CHARS:
            chunks.append(cur)
            cur = cur[-OVERLAP:] + "\n\n" + p   # carry some overlap forward
        else:
            cur = (cur + "\n\n" + p) if cur else p
    if cur:
        chunks.append(cur)
    return chunks


def load_chunks(ticker: str):
    sec_dir = OUTPUT_DIR / ticker / "sections"
    out = []
    for f in sorted(sec_dir.glob("item_*.txt")):
        item = f.stem.replace("item_", "")
        text = f.read_text(encoding="utf-8")
        if len(text) < SKIP_BELOW:
            continue
        for i, c in enumerate(split_text(text)):
            out.append({"id": f"{ticker}-{item}-{i}", "text": c,
                        "meta": {"ticker": ticker, "item": item, "chunk": i}})
    print(f"[chunk] {len(out)} chunks")
    return out


if __name__ == "__main__":
    from config import TICKER
    load_chunks(TICKER)