
import re
from pathlib import Path

import chromadb
import fitz
from sentence_transformers import SentenceTransformer


# ---------------------------------------
# 1. CONFIGURATION
# ---------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

PDF_PATH = BASE_DIR / "data" / "legal_documents" / "IPC_186045.pdf"

CHROMA_PATH = BASE_DIR / "data" / "chroma_db"

COLLECTION_NAME = "chatvocate_ipc_v1"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150
BATCH_SIZE = 32


# ---------------------------------------
# 2. TEXT CLEANING
# ---------------------------------------

def clean_text(text):

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ---------------------------------------
# 3. TEXT CHUNKING
# ---------------------------------------

def create_chunks(text):

    words = text.split()

    chunks = []

    current_chunk = []
    current_length = 0

    for word in words:

        word_length = len(word) + 1

        if current_length + word_length > CHUNK_SIZE:

            if current_chunk:

                chunks.append(" ".join(current_chunk))

            # Keep overlap from previous chunk
            overlap_words = []

            overlap_length = 0

            for previous_word in reversed(current_chunk):

                if overlap_length + len(previous_word) + 1 > CHUNK_OVERLAP:
                    break

                overlap_words.insert(0, previous_word)
                overlap_length += len(previous_word) + 1

            current_chunk = overlap_words
            current_length = overlap_length

        current_chunk.append(word)
        current_length += word_length

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    return chunks


# ---------------------------------------
# 4. EXTRACT PDF CONTENT
# ---------------------------------------

def extract_pdf_chunks():

    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"IPC PDF not found: {PDF_PATH}"
        )

    document = fitz.open(PDF_PATH)

    all_chunks = []

    print("Total PDF pages:", len(document))

    for page_number, page in enumerate(document, start=1):

        page_text = page.get_text("text")

        page_text = clean_text(page_text)

        if not page_text:
            continue

        page_chunks = create_chunks(page_text)

        for chunk_index, chunk in enumerate(page_chunks):

            all_chunks.append({
                "text": chunk,
                "metadata": {
                    "source": PDF_PATH.name,
                    "page": page_number,
                    "chunk_index": chunk_index
                }
            })

    document.close()

    return all_chunks


# ---------------------------------------
# 5. CREATE CHROMADB COLLECTION
# ---------------------------------------

def save_to_chroma(chunks):

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    # Replace an existing collection during a full rebuild
    existing_collections = [
        collection.name
        for collection in client.list_collections()
    ]

    if COLLECTION_NAME in existing_collections:

        print("Deleting existing collection for rebuild...")

        client.delete_collection(
            name=COLLECTION_NAME
        )

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    print("Loading embedding model...")

    model = SentenceTransformer(
        EMBEDDING_MODEL
    )

    print("Generating embeddings and saving chunks...")

    for start in range(0, len(chunks), BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        texts = [
            item["text"]
            for item in batch
        ]

        embeddings = model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        ids = [
            f"ipc_chunk_{index}"
            for index in range(start, start + len(batch))
        ]

        metadatas = [
            item["metadata"]
            for item in batch
        ]

        collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        print(
            f"Saved {min(start + len(batch), len(chunks))}"
            f"/{len(chunks)} chunks"
        )

    return collection


# ---------------------------------------
# 6. MAIN FUNCTION
# ---------------------------------------

def main():

    print("\nExtracting IPC PDF...")

    chunks = extract_pdf_chunks()

    print("Total extracted chunks:", len(chunks))

    if not chunks:
        raise ValueError(
            "No text extracted from the PDF. "
            "The PDF may require OCR."
        )

    collection = save_to_chroma(chunks)

    print("\nChromaDB ingestion completed.")

    print("Collection:", collection.name)

    print("Total stored documents:", collection.count())


if __name__ == "__main__":
    main()
