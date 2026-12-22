from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

FOOTER = "Maple Lane Footwear (fictional) - Customer Policy Handbook"


def load_chunks(path):
    reader = PdfReader(path)
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    chunks = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        text = text.replace(f"{FOOTER} Page {page_number}", "").strip()

        for piece in splitter.split_text(text):
            chunks.append({"text": piece, "page": page_number})

    return chunks


if __name__ == "__main__":
    chunks = load_chunks("data/store_handbook.pdf")
    print("Chunks:", len(chunks))

    for chunk in chunks:
        if chunk["page"] == 2:
            print(f"\n[page {chunk['page']}] {chunk['text']}")