from PyPDF2 import PdfReader

def extract_text_from_pdf(pdf_path):
    text = ""

    reader = PdfReader(pdf_path)

    for page in reader.pages:
        text += page.extract_text() + "\n"

    return text