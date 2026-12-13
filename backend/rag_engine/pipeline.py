
from .retriever import LegalRetriever
from .generator import LegalAnswerGenerator


class LegalRAGPipeline:

    def __init__(self):

        print("Initializing ChatVocate RAG pipeline...")

        self.retriever = LegalRetriever()
        self.generator = LegalAnswerGenerator()

        print("ChatVocate RAG pipeline ready.")

    def ask(self, question, history=None):

        # Step 1: Retrieve relevant IPC documents
        retrieved_chunks = self.retriever.retriever(
            question=question,
            top_k=4
        )

        # Step 2: Generate answer
        answer = self.generator.generate_answer(
            question=question,
            retrieved_chunks=retrieved_chunks,
            history=history
        )

        # Step 3: Prepare source references
        sources = []

        for chunk in retrieved_chunks:

            metadata = chunk.get("metadata", {})

            sources.append({
                "chunk_id": chunk.get("id"),
                "page": metadata.get(
                    "page",
                    metadata.get("page_number")
                ),
                "section": metadata.get("section"),
                "distance": chunk.get("distance")
            })

        return {
            "answer": answer,
            "sources": sources
        }
