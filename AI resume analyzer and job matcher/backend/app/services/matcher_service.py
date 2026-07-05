from abc import ABC, abstractmethod
import re
import collections
from typing import Dict, List, Any, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from backend.app.core.constants import ACTION_VERBS
from backend.app.utils import text_utils

# Standard English stop words for standalone keyword density analyzer
STOP_WORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your", "yours",
    "he", "him", "his", "she", "her", "it", "its", "they", "them", "their", "what",
    "which", "who", "whom", "this", "that", "am", "is", "are", "was", "were", "be",
    "been", "being", "have", "has", "had", "having", "do", "does", "did", "doing",
    "a", "an", "the", "and", "but", "if", "or", "because", "as", "until", "while",
    "of", "at", "by", "for", "with", "about", "against", "between", "into", "through",
    "during", "before", "after", "above", "below", "to", "from", "up", "down", "in",
    "out", "on", "off", "over", "under", "again", "further", "then", "once", "here",
    "there", "when", "where", "why", "how", "all", "any", "both", "each", "few",
    "more", "most", "other", "some", "such", "no", "nor", "not", "only", "own",
    "same", "so", "than", "too", "very", "s", "t", "can", "will", "just", "don",
    "should", "now", "with", "using", "through", "about", "within"
}


class BaseMatcher(ABC):
    @abstractmethod
    def calculate_similarity(self, resume_text: str, jd_text: str) -> float:
        """Returns similarity score between 0.0 and 1.0."""
        pass


class TFIDFMatcher(BaseMatcher):
    def calculate_similarity(self, resume_text: str, jd_text: str) -> float:
        if not resume_text.strip() or not jd_text.strip():
            return 0.0
        try:
            vectorizer = TfidfVectorizer(stop_words='english')
            tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        except Exception:
            # Fallback if vocabulary parsing fails (e.g. no words or single chars)
            return 0.0


def get_matcher() -> BaseMatcher:
    """Factory dependency injection helper for retrieving currentMatcher version."""
    return TFIDFMatcher()


def calculate_keyword_density(text: str, top_n: int = 10) -> Dict[str, float]:
    """Calculate percentage frequency of top keywords excluding stop words."""
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    filtered_words = [w for w in words if w not in STOP_WORDS]
    
    if not filtered_words:
        return {}
        
    total_words = len(filtered_words)
    counter = collections.Counter(filtered_words)
    
    density = {}
    for word, count in counter.most_common(top_n):
        density[word] = round((count / total_words) * 100, 2)
        
    return density


def perform_analysis(
    resume_text: str,
    parsed_profile: Dict[str, Any],
    job_description: str,
    matcher: BaseMatcher
) -> Dict[str, Any]:
    """Perform the full ATS and semantic matching report on the parsed resume."""
    
    # 1. Similarity score
    match_score = matcher.calculate_similarity(resume_text, job_description)
    match_percentage = round(match_score * 100, 1)
    
    # 2. Skill parsing
    resume_skills = parsed_profile.get("skills", [])
    jd_skills = text_utils.extract_skills_from_text(job_description)
    
    matching_skills = sorted(list(set(resume_skills) & set(jd_skills)))
    missing_skills = sorted(list(set(jd_skills) - set(resume_skills)))
    
    skill_coverage = 1.0
    if jd_skills:
        skill_coverage = len(matching_skills) / len(jd_skills)
    skill_coverage_pct = round(skill_coverage * 100, 1)
    
    # 3. Completeness Checklist
    has_name = bool(parsed_profile.get("name"))
    has_email = bool(parsed_profile.get("email"))
    has_phone = bool(parsed_profile.get("phone"))
    has_skills = len(resume_skills) > 0
    has_education = len(parsed_profile.get("education", [])) > 0
    has_experience = len(parsed_profile.get("experience", [])) > 0
    has_projects = len(parsed_profile.get("projects", [])) > 0
    
    checklist = {
        "Contact Name": has_name,
        "Contact Email": has_email,
        "Contact Phone": has_phone,
        "Skills Listed": has_skills,
        "Education Section": has_education,
        "Experience Section": has_experience,
        "Projects Section": has_projects
    }
    
    # Calculate completeness score (weighted out of 100)
    completeness_score = round((sum(checklist.values()) / len(checklist)) * 100, 1)
    
    # 4. Hybrid ATS score
    # Formula: 50% Match Similarity + 30% Skill Coverage + 20% Completeness
    ats_score = round(
        (match_percentage * 0.5) + (skill_coverage_pct * 0.3) + (completeness_score * 0.2),
        1
    )
    
    # 5. Word count & stats
    word_count = len(resume_text.split())
    sentence_count = len(re.split(r'[.!?]+', resume_text))
    keyword_density = calculate_keyword_density(resume_text, 10)
    
    # 6. Analyze checklist rules and generate Strengths / Weaknesses / Suggestions
    strengths = []
    weaknesses = []
    suggestions = []
    
    # Checklist strengths/weaknesses
    if has_name and has_email and has_phone:
        strengths.append("Complete contact details provided (Name, Email, and Phone number).")
    else:
        weaknesses.append("Missing essential contact elements on the resume.")
        suggestions.append("Ensure your full name, professional email address, and active phone number are visible at the top.")
        
    if has_skills:
        strengths.append(f"Identified {len(resume_skills)} core technical skills in the profile.")
    else:
        weaknesses.append("No technical skills section was detected.")
        suggestions.append("Create a dedicated 'Skills' section listing core competencies, tools, and languages.")
        
    # Section presence checks
    if has_experience:
        strengths.append("Detailed professional work experience history listed.")
    else:
        weaknesses.append("No clear 'Experience' section detected.")
        suggestions.append("Add a detailed 'Work Experience' or 'Employment History' section detailing your past roles.")
        
    if has_projects:
        strengths.append("Showcases hands-on technical or academic projects.")
    else:
        weaknesses.append("Resume misses a standalone 'Projects' section.")
        suggestions.append("Add a 'Projects' section highlighting the technologies used, problems solved, and achievements.")
        
    # Analyze action verbs in experience/projects
    all_experience_text = " ".join(parsed_profile.get("experience", [])) + " " + " ".join(parsed_profile.get("projects", []))
    lower_experience_text = all_experience_text.lower()
    
    found_verbs = [v for v in ACTION_VERBS if rf"\b{v}\b" in lower_experience_text or rf"\b{v}d\b" in lower_experience_text]
    if len(found_verbs) >= 5:
        strengths.append(f"Strong usage of impact-driven action verbs (e.g. {', '.join(found_verbs[:3])}).")
    else:
        weaknesses.append("Passive voice usage. Few action verbs were identified in roles descriptions.")
        suggestions.append("Start each bullet point in your Experience and Projects sections with strong action verbs (e.g., 'Led', 'Developed', 'Optimized').")
        
    # Analyze achievements (numbers, percentages, dollars)
    has_metrics = bool(re.search(r'\b(?:\d+%|\$\d+|\d+\s*usd|\d+\s*percent|million|billion)\b', all_experience_text))
    if has_metrics:
        strengths.append("Quantifies achievements with numbers, percentages, or financial impact metrics.")
    else:
        weaknesses.append("Role descriptions lack quantifiable details and outcomes.")
        suggestions.append("Quantify your project outcomes where possible (e.g., 'Reduced load times by 20%' or 'Managed a budget of $5k').")
        
    # Skill relevance checks
    if matching_skills:
        strengths.append(f"Shares {len(matching_skills)} skills matching the target Job Description.")
    if len(missing_skills) > 0:
        weaknesses.append(f"Misses {len(missing_skills)} important skills requested by the job description.")
        skills_to_add = missing_skills[:5]
        suggestions.append(f"Incorporate missing skills requested by the employer: {', '.join(skills_to_add)}.")
        
    # Word count limits
    if word_count < 300:
        weaknesses.append("Resume text is very short (under 300 words).")
        suggestions.append("Expand on your achievements, project definitions, and course work to make your application detailed.")
    elif word_count > 1000:
        weaknesses.append("Resume is lengthy (over 1000 words). It might exceed the ideal 1-2 page standard.")
        suggestions.append("Condense descriptions, focus on key milestones, and trim wordy paragraphs.")

    return {
        "match_score": match_percentage,
        "ats_score": ats_score,
        "analysis_results": {
            "missing_skills": missing_skills,
            "matching_skills": matching_skills,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "checklist": checklist,
            "metrics": {
                "completeness_score": completeness_score,
                "skill_coverage": skill_coverage_pct,
                "word_count": word_count,
                "sentence_count": sentence_count,
                "keyword_density": keyword_density
            }
        }
    }
