from backend.app.utils import text_utils


def test_clean_text():
    raw = "  Jane   Dev \n\n Senior Backend   Engineer "
    clean = text_utils.clean_text(raw)
    assert clean == "Jane Dev Senior Backend Engineer"


def test_extract_email():
    text = "Contact me at: alex.webb@example.com or webb@test.org"
    email = text_utils.extract_email(text)
    assert email == "alex.webb@example.com"
    
    no_email = "Just a sentence with no contact details."
    assert text_utils.extract_email(no_email) is None


def test_extract_phone():
    text = "My phone number is +1-202-555-0143 and office is (202) 555-0144"
    phone = text_utils.extract_phone(text)
    assert phone is not None
    assert "202" in phone
    
    no_phone = "Just text here."
    assert text_utils.extract_phone(no_phone) is None


def test_extract_name():
    text = "Resume\nJane Dev\nSenior Developer\njane.dev@example.com\n"
    name = text_utils.extract_name(text)
    assert name == "Jane Dev"


def test_extract_skills_from_text():
    text = "I have expertise in Python, FastAPI, Docker, and C++. I don't know Kubernetes."
    skills = text_utils.extract_skills_from_text(text)
    
    assert "python" in skills
    assert "fastapi" in skills
    assert "docker" in skills
    assert "c++" in skills
    assert "kubernetes" in skills  # matched because it's listed in the text
    assert "react" not in skills  # not in text


def test_extract_sections():
    text = """
Jane Dev
jane.dev@example.com

SKILLS
Python, FastAPI, SQL

WORK EXPERIENCE
Senior Engineer at Software Corp.
- Designed REST APIs.

EDUCATION
B.S. in Computer Science
Stanford University
"""
    sections = text_utils.extract_sections(text)
    assert "fastapi" in sections["skills"].lower()
    assert "software corp" in sections["experience"].lower()
    assert "stanford" in sections["education"].lower()
