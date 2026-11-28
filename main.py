from config import TICKER, TICKERS
from download import download_10k
from extract_html import extract_main_html
from parse_sections import parse


def run(ticker: str, skip_download: bool = True):
    print(f"\n===== {ticker} =====")
    if not skip_download:
        download_10k(ticker)
    html_path = extract_main_html(ticker)
    parse(html_path, ticker)


if __name__ == "__main__":
    for t in TICKERS:
        try:
            run(t, skip_download=(t == "AAPL"))
        except Exception as e:
            print(f"[error] {t}: {e}")