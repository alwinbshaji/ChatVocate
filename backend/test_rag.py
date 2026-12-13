
from rag_engine.pipeline import LegalRAGPipeline

pipeline = LegalRAGPipeline()

result = pipeline.ask(
    "What is Section 302 of the Indian Penal Code?"
)

print("\nANSWER:")
print(result["answer"])

print("\nSOURCES:")
for source in result["sources"]:
    print(source)
