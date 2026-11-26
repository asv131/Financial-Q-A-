import re
from pathlib import Path
from bs4 import BeautifulSoup
from config import OUTPUT_DIR

ITEM_PATTERN = re.compile(r"(?im)^\s*item\s+(\d{1,2}[abc]?)\b")


def html_to_text(html_path: Path) -> str:
    soup = BeautifulSoup(html_path.read_text(encoding="utf-8"), "lxml")
    for tag in soup.find_all(["script", "style", "ix:header"]):
        tag.decompose()                       # drop hidden/metadata content
    text = soup.get_text("\n")
    text = re.sub(r"[ \t\xa0]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text


def split_sections(text: str) -> dict:
    matches = [(m.group(1).upper(), m.start()) for m in ITEM_PATTERN.finditer(text)]
    best = {}
    for i, (key, start) in enumerate(matches):
        end = matches[i + 1][1] if i + 1 < len(matches) else len(text)
        # the table of contents also has "Item 1A" etc., but its span is tiny,
        # so keep the longest span per item = the real section
        if key not in best or (end - start) > (best[key][1] - best[key][0]):
            best[key] = (start, end)
    return {k: text[s:e].strip() for k, (s, e) in best.items()}


def save_sections(sections: dict, ticker: str):
    out_dir = OUTPUT_DIR / ticker / "sections"
    out_dir.mkdir(parents=True, exist_ok=True)
    for key, body in sections.items():
        (out_dir / f"item_{key}.txt").write_text(body, encoding="utf-8")
        print(f"[parse] Item {key:>3}: {len(body):>9,} chars")
    print("[parse] saved to:", out_dir)


def parse(html_path: Path, ticker: str):
    text = html_to_text(html_path)
    print(f"[parse] total text: {len(text):,} chars")
    sections = split_sections(text)
    save_sections(sections, ticker)
    return sections