import pytesseract
from PIL import Image
from pdf2image import convert_from_bytes
from io import BytesIO
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def perform_ocr_on_image(image: Image.Image) -> str:
    """Perform OCR on a PIL Image"""
    try:
        text = pytesseract.image_to_string(image)
        return text.strip()
    except Exception as e:
        logger.error(f"OCR error: {e}")
        raise Exception(f"OCR processing failed: {str(e)}")


def perform_ocr_on_pdf(file_content: bytes) -> Optional[str]:
    """
    Convert PDF pages to images and perform OCR on each page.
    Returns extracted text from all pages.
    """
    try:
        # Convert PDF to images
        images = convert_from_bytes(file_content)
        
        if not images:
            return None
        
        text_parts = []
        for image in images:
            try:
                page_text = perform_ocr_on_image(image)
                if page_text:
                    text_parts.append(page_text)
            except Exception as e:
                logger.warning(f"OCR failed on a page: {e}")
                continue
        
        if not text_parts:
            return None
        
        return "\n\n".join(text_parts)
        
    except Exception as e:
        logger.error(f"PDF to image conversion error: {e}")
        raise Exception(f"OCR processing failed: {str(e)}")


def perform_ocr(file_content: bytes, is_pdf: bool = True) -> Optional[str]:
    """
    Main OCR function. Handles both PDF and image files.
    """
    if is_pdf:
        return perform_ocr_on_pdf(file_content)
    else:
        # For image files (if needed in future)
        try:
            image = Image.open(BytesIO(file_content))
            return perform_ocr_on_image(image)
        except Exception as e:
            logger.error(f"Image OCR error: {e}")
            raise Exception(f"OCR processing failed: {str(e)}")

