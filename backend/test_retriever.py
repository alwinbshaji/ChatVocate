
from rag_engine.retriever import LegalRetriever

retriever = LegalRetriever()

results = retriever.retriever(
    "What is Section 302 of the Indian Penal Code?",
    top_k=4
)

print("\nRetrieved documents:", len(results))

for index, result in enumerate(results, start=1):

    print(f"\nSOURCE {index}")
    print("Page:", result["metadata"].get("page"))
    print("Chunk ID:", result["id"])
    print("Distance:", result["distance"])
    print("Content:", result["content"][:500])
