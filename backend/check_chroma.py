
from pathlib import Path
import chromadb

BASE_DIR = Path(__file__).resolve().parent
CHROMA_PATH = BASE_DIR / "data" / "chroma_db"

print("Database path:", CHROMA_PATH)
print("Database folder exists:", CHROMA_PATH.exists())

client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collections = client.list_collections()

print("\nAvailable collections:")

if not collections:
    print("No collections found.")

for collection in collections:
    print("Collection name:", collection.name)
    print("Document count:", collection.count())
