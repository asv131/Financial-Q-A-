import re
from pathlib import Path
from bs4 import BeautifulSoup
from config import OUTPUT_DIR

ITEM_PATTERN = re.compile(r"(?im)^\s*item\s+(\d{1,2}[abc]?)\b")

ORDER = ["1", "1A", "1B", "1C", "2", "3", "4", "5", "6", "7", "7A", "8",
         "9", "9A", "9B", "9C", "10", "11", "12", "13", "14", "15", "16"]
RANK = {k: i for i, k in enumerate(ORDER)}


def html_to_text(html_path: Path) -> str:
    soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "lxml")
    for tag in soup.find_all(["script", "style", "ix:header"]):
        tag.decompose()
    text = soup.get_text("\n")
    text = re.sub(r"[ \t\xa0]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text


def split_sections(text: str) -> dict:
    matches = [(m.group(1).upper(), m.start()) for m in ITEM_PATTERN.finditer(text)]
    matches = [(k, s) for k, s in matches if k in RANK]

    best = {}
    for i, (key, start) in enumerate(matches):
        # end at the next heading for a LATER item; ignore stray or repeated mentions
        end = len(text)
        for k2, s2 in matches[i + 1:]:
            if RANK[k2] > RANK[key]:
                end = s2
                break
        # the table of contents also matches, but its span is tiny,
        # so keep the longest span per item = the real section
        if key not in best or (end - start) > (best[key][1] - best[key][0]):
            best[key] = (start, end)
    sections = {k: text[s:e].strip() for k, (s, e) in best.items()}
    # Item 16 is last, so its table-of-contents entry spans the whole filing.
    # Use the final "Item 16" heading instead and cap its length.
    last16 = [s for k, s in matches if k == "16"]
    if last16:
        sections["16"] = text[last16[-1]:last16[-1] + 15_000].strip()
    return sections

def save_sections(sections: dict, ticker: str):
    out_dir = OUTPUT_DIR / ticker / "sections"
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("item_*.txt"):
        old.unlink()                      # remove stale files from earlier parses
    for key, body in sections.items():
        (out_dir / f"item_{key}.txt").write_text(body, encoding="utf-8")
        print(f"[parse] Item {key:>3}: {len(body):>9,} chars")
    print("[parse] saved to:", out_dir)


def parse(html_path: Path, ticker: str):
    text = html_to_text(html_path)
    print(f"[parse] total text: {len(text):,} chars")
    sections = split_sections(text)
    save_sections(sections, ticker)
    for key in ("1A", "7", "8"):
        if len(sections.get(key, "")) < 10_000:
            print(f"[parse] WARNING: Item {key} is suspiciously short")
    return sections