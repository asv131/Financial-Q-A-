from sec_edgar_downloader import Downloader
from config import FILINGS_DIR, USER_NAME, EMAIL


def download_10k(ticker: str, limit: int = 1):
    dl = Downloader(USER_NAME, EMAIL, str(FILINGS_DIR))
    dl.get("10-K", ticker, limit=limit)
    print(f"[download] {ticker}: done")


if __name__ == "__main__":
    from config import TICKER
    download_10k(TICKER)