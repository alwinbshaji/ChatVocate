from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

#backend directory
BASE_DIR =Path(__file__).resolve().parent.parent

#existing chromaDBlocation
CHROMA_PATH = BASE_DIR / "data" / "chroma_db"

#existing colletion name
COLLECTION_NAME = "chatvocate_ipc_v1"

#embedding model used when creating the collection
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

class LegalRetriever:

    def __init__(self):

        print("Loading embedding model..")

        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)

        print("Connecting to ChromaDB...")

        self.client = chromadb.PersistentClient(
            path=str(CHROMA_PATH)
        )

        self.collection = self.client.get_collection(
            name = COLLECTION_NAME
        )

        print("Connected to IPC Collection.")

    def retriever(self,question,top_k=4):

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        #convert the question into embeddings
        question_embeddings = self.embedding_model.encode(
            question,
            normalize_embeddings=True
        )

        #search chromadb
        results = self.collection.query(
            query_embeddings=[
                question_embeddings.tolist()
            ],
            n_results=top_k,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        ids = results.get("ids", [[]])[0]

        retrieved_chunks = []

        for document,metadata,distance,chunk_id in zip(
            documents,metadatas,distances,ids
        ):
            retrieved_chunks.append({
                "id":chunk_id,
                "content":document,
                "metadata" : metadata or {},
                "distance": distance
            })
        return retrieved_chunks