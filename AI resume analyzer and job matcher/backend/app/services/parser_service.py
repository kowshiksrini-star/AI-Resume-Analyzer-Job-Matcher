import io
import logging
from typing import Dict, Any
import PyPDF2
import docx
from backend.app.core.exceptions import AppException
from backend.app.utils import text_utils

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract plain text from PDF file bytes using PyPDF2."""
    try:
        pdf_file = io.BytesIO(file_bytes)
        reader = PyPDF2.PdfReader(pdf_file)
        text_list = []
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                text_list.append(page_text)
        return "\n".join(text_list)
    except Exception as e:
        logger.error(f"Error parsing PDF file: {str(e)}")
        raise AppException(
            message="Failed to parse PDF document. Ensure it is not corrupted or password-protected.",
            status_code=400,
            details=[str(e)]
        )


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract plain text from Word document bytes using python-docx."""
    try:
        docx_file = io.BytesIO(file_bytes)
        doc = docx.Document(docx_file)
        text_list = []
        for paragraph in doc.paragraphs:
            if paragraph.text:
                text_list.append(paragraph.text)
        
        # Also parse tables if present
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text:
                        text_list.append(cell.text)
                        
        return "\n".join(text_list)
    except Exception as e:
        logger.error(f"Error parsing DOCX file: {str(e)}")
        raise AppException(
            message="Failed to parse DOCX document. Ensure it is a valid Word document.",
            status_code=400,
            details=[str(e)]
        )


def parse_resume(file_bytes: bytes, filename: str) -> Dict[str, Any]:
    """Parse resume bytes into structured fields based on file extensions."""
    ext = filename.split(".")[-1].lower()
    
    if ext == "pdf":
        raw_text = extract_text_from_pdf(file_bytes)
    elif ext in ["docx", "doc"]:
        raw_text = extract_text_from_docx(file_bytes)
    else:
        raise AppException(
            message=f"Unsupported file format '.{ext}'. Only PDF and DOCX files are allowed.",
            status_code=400
        )
        
    if not raw_text.strip():
        raise AppException(
            message="The uploaded document seems to be empty or unscannable.",
            status_code=400
        )
        
    # Extract details
    name = text_utils.extract_name(raw_text)
    email = text_utils.extract_email(raw_text)
    phone = text_utils.extract_phone(raw_text)
    skills = text_utils.extract_skills_from_text(raw_text)
    sections = text_utils.extract_sections(raw_text)
    
    # Structure parsed profile
    parsed_profile = {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": skills,
        "education": sections["education"].split("\n") if sections["education"] else [],
        "experience": sections["experience"].split("\n") if sections["experience"] else [],
        "projects": sections["projects"].split("\n") if sections["projects"] else []
    }
    
    return {
        "raw_text": raw_text,
        "parsed_profile": parsed_profile
    }
