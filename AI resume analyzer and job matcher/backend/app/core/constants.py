# Constants for Resume Parsing and Skill Matching

SKILL_CATEGORIES = {
    "languages": [
        "python", "javascript", "typescript", "c++", "c#", "go", "rust", "java", "kotlin",
        "swift", "ruby", "php", "r", "sql", "html", "css", "matlab", "scala", "shell"
    ],
    "frameworks": [
        "fastapi", "django", "flask", "react", "vue", "angular", "next.js", "nuxt",
        "express", "nestjs", "spring boot", "laravel", "rails", "jquery", "bootstrap", "tailwind"
    ],
    "databases": [
        "postgresql", "mysql", "sqlite", "mongodb", "redis", "elasticsearch", "cassandra",
        "dynamodb", "mariadb", "oracle", "sql server", "neo4j"
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "git", "github actions",
        "terraform", "ansible", "prometheus", "grafana", "nginx", "apache", "linux", "circleci"
    ],
    "data_ml": [
        "tensorflow", "pytorch", "keras", "scikit-learn", "numpy", "pandas", "spark",
        "hadoop", "tableau", "powerbi", "opencv", "nltk", "spacy", "airflow", "mlflow"
    ],
    "concepts": [
        "rest api", "graphql", "microservices", "system design", "agile", "scrum",
        "unit testing", "ci/cd", "ci / cd", "oop", "mvc", "data structures", "algorithms"
    ]
}

# Flatten list of all skills for lookup
ALL_SKILLS = []
for category_skills in SKILL_CATEGORIES.values():
    ALL_SKILLS.extend(category_skills)

# Action verbs commonly looked for in resumes (indicates strong impact)
ACTION_VERBS = [
    "led", "managed", "developed", "designed", "created", "built", "implemented",
    "analyzed", "optimized", "automated", "improved", "programmed", "spearheaded",
    "coordinated", "formulated", "facilitated", "architected", "executed", "pioneered",
    "overhauled", "mentored", "collaborated", "achieved", "delivered", "resolved"
]

# Standard section header triggers for text extraction
SECTION_HEADERS = {
    "skills": ["skills", "technical skills", "skills & tools", "technologies", "expertise", "core competencies"],
    "education": ["education", "academic background", "academic qualifications", "qualifications", "education & certifications"],
    "experience": ["experience", "work experience", "professional experience", "employment history", "work history"],
    "projects": ["projects", "personal projects", "academic projects", "key projects", "selected projects"]
}
