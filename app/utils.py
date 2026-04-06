import os
from pypdf import PdfReader


def extract_text_from_pdf(file_path):
    """Extracts all text from a PDF file given its local path."""
    text = ""
    try:
        reader = PdfReader(file_path)

        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"

        return text.strip()

    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return None


def allowed_file(filename):
    """Check if the file extension is allowed (PDF only for now)."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'


def chunk_text(text, chunk_size=1000, chunk_overlap=200):
    """
    Splits text into overlapping chunks.

    Example:
    Chunk 1 → characters 0–1000  
    Chunk 2 → characters 800–1800  

    Why overlap?
    → Prevents losing context between chunks (VERY important for RAG)
    """
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]

        if chunk:
            chunks.append(chunk)

        start += (chunk_size - chunk_overlap)

    return chunks