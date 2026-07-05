from backend.app.services.matcher_service import TFIDFMatcher, perform_analysis, calculate_keyword_density


def test_tfidf_matcher_similarity():
    matcher = TFIDFMatcher()
    
    # Identical texts
    text1 = "Python developer with experience in FastAPI and Docker."
    text2 = "Python developer with experience in FastAPI and Docker."
    sim_identical = matcher.calculate_similarity(text1, text2)
    assert sim_identical > 0.99
    
    # Completely different texts
    text3 = "Gardening and flowers growing in a park."
    sim_different = matcher.calculate_similarity(text1, text3)
    assert sim_different < 0.25


def test_calculate_keyword_density():
    text = "FastAPI is great. FastAPI is fast. I love FastAPI. Using python with FastAPI is awesome."
    density = calculate_keyword_density(text, top_n=3)
    
    assert "fastapi" in density
    assert density["fastapi"] > 30.0  # high frequency


def test_perform_analysis():
    resume_text = """
Jane Dev
jane.dev@example.com
123-456-7890
Skills: Python, FastAPI, Docker, SQL, PostgreSQL
Experience: Developed REST APIs using FastAPI and PostgreSQL. Docker containerization.
Education: BS Computer Science
Projects: Built an API gateway using FastAPI.
"""
    parsed_profile = {
        "name": "Jane Dev",
        "email": "jane.dev@example.com",
        "phone": "123-456-7890",
        "skills": ["python", "fastapi", "docker", "sql", "postgresql"],
        "education": ["BS Computer Science"],
        "experience": ["Developed REST APIs using FastAPI and PostgreSQL.", "Docker containerization."],
        "projects": ["Built an API gateway using FastAPI."]
    }
    
    job_description = """
Requirements:
- Strong skills in Python and SQL databases.
- Practical experience with FastAPI web framework.
- Experience with Docker containers.
- Kubernetes deployment is a plus.
"""
    
    matcher = TFIDFMatcher()
    results = perform_analysis(resume_text, parsed_profile, job_description, matcher)
    
    assert "match_score" in results
    assert "ats_score" in results
    
    details = results["analysis_results"]
    assert "python" in details["matching_skills"]
    assert "fastapi" in details["matching_skills"]
    assert "kubernetes" in details["missing_skills"]
    
    # Checklist checks
    checklist = details["checklist"]
    assert checklist["Contact Name"] is True
    assert checklist["Contact Email"] is True
    assert checklist["Contact Phone"] is True
    
    # Strengths and suggestions lists
    assert len(details["strengths"]) > 0
    assert len(details["suggestions"]) > 0
