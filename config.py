from pathlib import Path

BASE_DIR = Path(__file__).parent          # always the project folder
FILINGS_DIR = BASE_DIR / "filings"
OUTPUT_DIR = BASE_DIR / "output"

USER_NAME = "Avneet Singh"
EMAIL = "youractual@gmail.com"                  # use your real email (SEC requires it)

TICKERS =["AAPL", "MSFT", "GOOGL"]
TICKER = "AAPL"