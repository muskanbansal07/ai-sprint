from pypdf import PdfReader

def clean_text(raw: str) -> str:
    """Joins hyphenated line breaks and collapses whitespace."""
    text = raw.replace("-\n", "")
    text = " ".join(text.split())
    return text

def parse_pdf(path) -> list[tuple[int, str]]:
    """Extract clean text from each page of a pdf."""
    reader = PdfReader(path)
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = clean_text(page.extract_text())
        if not text:
            continue
        pages.append((page_number, text))
    if not pages:
        raise ValueError(f"No text found at {path}. File may be a scanned PDF that needs OCR.")
    return pages
    
