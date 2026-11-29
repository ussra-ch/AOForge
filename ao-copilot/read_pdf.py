from pypdf import PdfReader

reader = PdfReader("tender.pdf")

for page_number, page in enumerate(reader.pages, start=1):
    text = page.extract_text()
    print(f"--- Page {page_number} ---")
    print(text)