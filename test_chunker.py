from rag.pdf_reader import extract_text_from_pdf
from rag.chunker import create_chunks

pdf_path = "data/sample.pdf"

text = extract_text_from_pdf(pdf_path)

chunks = create_chunks(text)

print("Total Chunks:", len(chunks))

print("\nFirst Chunk:\n")
print(chunks[0])