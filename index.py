import chromadb
from config import BASE_DIR, TICKER
from chunk import load_chunks

client = chromadb.PersistentClient(path=str(BASE_DIR / "db"))


def build_index(ticker: str):
    col = client.get_or_create_collection("filings")
    chunks = load_chunks(ticker)
    col.upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        metadatas=[c["meta"] for c in chunks],
    )
    print(f"[index] stored {col.count()} chunks")


if __name__ == "__main__":
    build_index(TICKER)