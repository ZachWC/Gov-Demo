from pypdf import PdfReader
from io import BytesIO
from typing import Optional


def extract_text_from_pdf(file_content: bytes) -> Optional[str]:
    """
    Extract text from a PDF file.
    Returns None if the PDF appears to be scanned (no extractable text).
    """
    try:
        pdf_file = BytesIO(file_content)
        reader = PdfReader(pdf_file)
        
        text_parts = []
        total_chars = 0
        
        for page_num, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
                    total_chars += len(page_text.strip())
            except Exception as e:
                # If extraction fails on a page, continue
                continue
        
        # If we extracted very little text, it's likely a scanned PDF
        if total_chars < 50:
            return None
        
        extracted_text = "\n\n".join(text_parts)
        return extracted_text.strip() if extracted_text.strip() else None
        
    except Exception as e:
        # If PDF reading fails entirely, it might be corrupted or scanned
        return None


def is_scanned_pdf(file_content: bytes) -> bool:
    """Check if a PDF is likely scanned (has no extractable text)"""
    extracted = extract_text_from_pdf(file_content)
    return extracted is None or len(extracted.strip()) < 50

