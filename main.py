from config import TICKER
from download import download_10k
from extract_html import extract_main_html
from parse_sections import parse


def run(ticker: str, skip_download: bool = True):
    if not skip_download:
        download_10k(ticker)
    html_path = extract_main_html(ticker)
    parse(html_path, ticker)


if __name__ == "__main__":
    run(TICKER, skip_download=True)   # you already downloaded AAPL