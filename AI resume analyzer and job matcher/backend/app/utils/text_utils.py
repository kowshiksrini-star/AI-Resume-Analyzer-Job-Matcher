import re
from typing import Dict, List, Optional
from backend.app.core.constants import ALL_SKILLS, SECTION_HEADERS


def clean_text(text: str) -> str:
    """Normalize whitespace and clean up line endings."""
    if not text:
        return ""
    # Replace multiple spaces/newlines with single ones
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def extract_email(text: str) -> Optional[str]:
    """Extract first email address from text using regex."""
    pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
    match = re.search(pattern, text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    """Extract telephone numbers from text using regex."""
    # Matches international format, standard US format, dashes, spaces, parentheses
    pattern = r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    match = re.search(pattern, text)
    return match.group(0) if match else None


def extract_name(text: str) -> Optional[str]:
    """Attempt to extract candidate name from the top lines of the resume."""
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if not lines:
        return None

    # Heuristic: Filter out contact detail lines and look at first 3 lines
    for line in lines[:3]:
        # Skip if it looks like email, phone, or contains common non-name terms
        if "@" in line or any(char.isdigit() for char in line):
            continue
        if len(line.split()) >= 2 and len(line.split()) <= 4:
            # Clean name line (remove titles like Resume, CV, etc.)
            clean_line = re.sub(r'(?i)(resume|cv|curriculum vitae|profile)', '', line).strip()
            if clean_line:
                return clean_line

    # Fallback to first non-empty line
    return lines[0] if lines else None


def extract_sections(text: str) -> Dict[str, str]:
    """Segment resume text into standard resume sections based on headers."""
    sections = {
        "skills": "",
        "education": "",
        "experience": "",
        "projects": ""
    }
    
    lines = text.split("\n")
    current_section = None
    
    for line in lines:
        clean_line = line.strip().lower()
        is_header = False
        
        # Check if line matches a known section header
        for sec_name, keywords in SECTION_HEADERS.items():
            for kw in keywords:
                # To prevent matching keywords mid-sentence, headers should be short
                if clean_line == kw or (clean_line.startswith(kw) and len(clean_line) < len(kw) + 4 and len(clean_line.split()) < 4):
                    current_section = sec_name
                    is_header = True
                    break
            if is_header:
                break
        
        if is_header:
            continue
            
        if current_section:
            sections[current_section] += line + "\n"
            
    # Clean up results
    for key in sections:
        sections[key] = sections[key].strip()
        
    return sections


def extract_skills_from_text(text: str) -> List[str]:
    """Scan text for predefined list of tech skills using symbols-aware word boundaries."""
    text_lower = text.lower()
    found_skills = set()
    
    for skill in ALL_SKILLS:
        escaped_skill = re.escape(skill)
        # Matches the skill only if preceded and followed by non-alphanumeric (or start/end of string),
        # allowing special chars like +, #, . at the ends of skills
        pattern = rf"(?:^|[^a-zA-Z0-9#\+])({escaped_skill})(?:$|[^a-zA-Z0-9#\+])"
        if re.search(pattern, text_lower):
            found_skills.add(skill)
            
    return sorted(list(found_skills))
