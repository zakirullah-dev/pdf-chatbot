from pypdf import PdfReader

reader = PdfReader("data/store_handbook.pdf")
print("Pages:", len(reader.pages))

for page_number, page in enumerate(reader.pages, start=1):
    text = page.extract_text()
    print(f"\n--- Page {page_number} ({len(text)} characters) ---")
    print(text[:150])