from datetime import datetime
from typing import Dict, List, Any

# Dictionary mapping popular tech skills to specific categorized interview questions
SKILL_QUESTIONS = {
    "python": {
        "easy": "What are the key differences between Python lists and tuples, and when would you use each?",
        "medium": "Explain memory management in Python, specifically how reference counting and garbage collection work.",
        "hard": "How would you optimize a high-throughput, CPU-bound parsing task in Python, taking the GIL into consideration?"
    },
    "fastapi": {
        "easy": "What is FastAPI, and how does it utilize Pydantic for request and response validation?",
        "medium": "How do you implement and use custom dependency injection (`Depends`) in FastAPI routers?",
        "hard": "How would you structure a FastAPI application to handle asynchronous database connections efficiently under heavy load?"
    },
    "django": {
        "easy": "Can you explain the MVC/MVT architecture of Django?",
        "medium": "How do Django migrations work under the hood, and how do you handle migrations in a production database without downtime?",
        "hard": "Explain how you would optimize database queries in Django to prevent N+1 query problems using `select_related` and `prefetch_related`."
    },
    "sql": {
        "easy": "What is the difference between INNER JOIN, LEFT JOIN, and RIGHT JOIN in SQL?",
        "medium": "How do database indexes speed up queries, and what are the trade-offs of having too many indexes?",
        "hard": "How would you troubleshoot a slow-running SQL query, and what strategies would you use to refactor it (e.g., analyzing execution plans, partitioning)?"
    },
    "docker": {
        "easy": "What is the difference between a Docker image and a Docker container?",
        "medium": "How do you optimize a Dockerfile to reduce image size using multi-stage builds and layer caching?",
        "hard": "Explain Docker networking modes and how you would troubleshoot a communication failure between two isolated Docker containers."
    },
    "kubernetes": {
        "easy": "What is a Kubernetes Pod, and how does it differ from a Docker container?",
        "medium": "Explain the role of a Kubernetes Deployment and how it manages rolling updates and self-healing.",
        "hard": "How would you design a zero-downtime deployment strategy for a microservices app in Kubernetes, including liveness and readiness probes?"
    },
    "react": {
        "easy": "What is the virtual DOM, and how does React use it to optimize rendering performance?",
        "medium": "Explain the React component lifecycle hooks and how you would replicate them using the `useEffect` hook.",
        "hard": "How would you implement state management in a large-scale React application, and how do you prevent unnecessary re-renders?"
    },
    "aws": {
        "easy": "What is the difference between Amazon EC2 and Amazon S3?",
        "medium": "How does AWS IAM (Identity and Access Management) ensure secure access controls, and what is the principle of least privilege?",
        "hard": "Design a highly available, multi-region architecture on AWS for a web application, including load balancers, auto-scaling, and database replication."
    }
}


def generate_cover_letter(
    candidate_name: str,
    email: str,
    phone: str,
    matching_skills: List[str],
    job_title: str,
    company: str
) -> str:
    """Generate a highly professional cover letter tailored to the job description."""
    date_str = datetime.utcnow().strftime("%B %d, %Y")
    
    # Select top skills for highlight
    skills_to_highlight = matching_skills[:4]
    if not skills_to_highlight:
        skills_to_highlight = ["software development", "problem solving", "system design"]
        
    skills_text = ", ".join(skills_to_highlight[:-1]) + f", and {skills_to_highlight[-1]}" if len(skills_to_highlight) > 1 else skills_to_highlight[0]
    
    letter = f"""{candidate_name or "Candidate Name"}
{email or "candidate@email.com"} | {phone or "+1-000-000-0000"}
{date_str}

Hiring Committee
{company or "Target Company"}

Subject: Application for {job_title or "Software Engineer"} Position

Dear Hiring Manager,

I am writing to express my strong interest in the {job_title or "Software Engineer"} position at {company or "your organization"}. With my background in technology and my hands-on experience, I am confident that I can make a significant contribution to your engineering team.

My technical toolkit includes specialized experience in {skills_text}. Throughout my professional history, I have focused on developing reliable, clean, and highly maintainable software systems. I enjoy analyzing complex problem spaces and structuring clean code architectures that adapt to business growth.

I am particularly drawn to {company or "your organization"} because of your focus on innovation and technical excellence. I am excited by the opportunity to apply my skills to your projects and work alongside your team to deliver robust digital solutions.

Thank you for your time and consideration. I would welcome the opportunity to discuss my qualifications further in a personal interview.

Sincerely,

{candidate_name or "Candidate Name"}"""
    
    return letter


def generate_interview_questions(
    skills: List[str],
    missing_skills: List[str],
    job_title: str
) -> Dict[str, List[str]]:
    """Generate interview questions categorized by difficulty based on skills and missing skills."""
    easy_questions = []
    medium_questions = []
    hard_questions = []
    
    # 1. Look up questions for matching candidate skills
    matched_skills = [s for s in skills if s in SKILL_QUESTIONS]
    for skill in matched_skills[:3]:
        questions = SKILL_QUESTIONS[skill]
        easy_questions.append(questions["easy"])
        medium_questions.append(questions["medium"])
        hard_questions.append(questions["hard"])
        
    # 2. Add questions for missing skills to test potential growth
    missing_lookup = [s for s in missing_skills if s in SKILL_QUESTIONS]
    for skill in missing_lookup[:2]:
        questions = SKILL_QUESTIONS[skill]
        easy_questions.append(f"[Skill Gap Check] {questions['easy']}")
        medium_questions.append(f"[Skill Gap Check] {questions['medium']}")
        hard_questions.append(f"[Skill Gap Check] {questions['hard']}")
        
    # 3. Fill in generic questions if we don't have enough specific ones
    if len(easy_questions) < 3:
        easy_questions.append(f"What are the main architectural constraints you consider when designing a backend for a {job_title} application?")
    if len(medium_questions) < 3:
        medium_questions.append("Can you describe a challenging technical bug you encountered in a previous project and how you diagnosed and resolved it?")
    if len(hard_questions) < 3:
        hard_questions.append("How do you handle scaling bottlenecks and database query optimization in your production systems?")

    return {
        "easy": easy_questions[:4],
        "medium": medium_questions[:4],
        "hard": hard_questions[:4]
    }
