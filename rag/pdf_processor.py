
import pymupdf


def extract_text_from_pdf(pdf_path):
    """Extract text from a PDF file."""

    document = pymupdf.open(pdf_path)
    pages_text = []

    for page_number, page in enumerate(document, start=1):
        text = page.get_text()

        if text.strip():
            pages_text.append({
                "page": page_number,
                "text": text
            })

    document.close()

    return pages_text
