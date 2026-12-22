import chromadb

from chunk_pdf import load_chunks

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection(
    "handbook", metadata={"hnsw:space": "cosine"}
)

chunks = load_chunks("data/store_handbook.pdf")
collection.upsert(
    ids=[f"chunk-{i}" for i in range(len(chunks))],
    documents=[chunk["text"] for chunk in chunks],
    metadatas=[{"page": chunk["page"]} for chunk in chunks],
)
print("Stored chunks:", collection.count())

questions = [
    "How many days do I have to return unworn shoes?",
    "How much is express delivery?",
    "How long is the warranty on work boots?",
    "Do you sell gift cards?",
    "Do you have a loyalty program?",
    "Can I pay with PayPal?",
]

for question in questions:
    results = collection.query(query_texts=[question], n_results=2)
    print(f"\nQuestion: {question}")

    for text, meta, distance in zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    ):
        print(f"  page {meta['page']} | distance {distance:.2f} | {text[:70]!r}")