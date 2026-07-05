import os
import docx

def create_backend_resume(filepath: str):
    doc = docx.Document()
    
    # Title
    doc.add_heading("Jane Dev", level=0)
    doc.add_paragraph("jane.dev@example.com | +1-202-555-0143 | San Francisco, CA")
    
    # Summary
    doc.add_heading("Professional Summary", level=1)
    doc.add_paragraph(
        "Highly motivated Senior Backend Engineer with 5+ years of experience designing, "
        "implementing, and maintaining complex web architectures. Proven record in increasing server "
        "efficiency, building secure microservices, and implementing RESTful APIs."
    )
    
    # Skills
    doc.add_heading("Technical Skills", level=1)
    doc.add_paragraph("Programming Languages: Python, Go, SQL, Bash")
    doc.add_paragraph("Frameworks & Technologies: FastAPI, Django, Flask, REST API, GraphQL")
    doc.add_paragraph("Databases & Cache: PostgreSQL, MySQL, Redis, MongoDB")
    doc.add_paragraph("DevOps & Cloud: Docker, Kubernetes, AWS, Jenkins, GitHub Actions")
    doc.add_paragraph("Core Concepts: System Design, Microservices, Unit Testing, OOP, Agile")
    
    # Experience
    doc.add_heading("Work Experience", level=1)
    p1 = doc.add_paragraph()
    p1.add_run("Backend Tech Lead | Software Corp | 2023 - Present\n").bold = True
    p1.add_run(
        "• Led a team of 4 engineers to architect and build a high-performance REST API using FastAPI and PostgreSQL, reducing latency by 35%.\n"
        "• Managed dockerization and deployment of microservices on AWS EKS using Kubernetes and Helm.\n"
        "• Optimized SQL queries and database indexes, saving $10k annually in cloud hosting costs.\n"
        "• Mentored junior developers and instituted automated testing routines using pytest."
    )
    
    p2 = doc.add_paragraph()
    p2.add_run("Software Engineer | Cloud Solutions | 2021 - 2023\n").bold = True
    p2.add_run(
        "• Developed backend microservices using Django and Flask, connecting to Redis cache.\n"
        "• Created automated CI/CD deployment pipelines using Jenkins and GitHub Actions.\n"
        "• Designed database schemas and migrated 1M+ legacy user records to PostgreSQL with zero downtime."
    )
    
    # Projects
    doc.add_heading("Personal Projects", level=1)
    p3 = doc.add_paragraph()
    p3.add_run("Microservice Gateway | Python, Docker, Redis\n").bold = True
    p3.add_run(
        "• Built an API gateway microservice in Python using FastAPI that routes incoming web requests, "
        "managing rate limiting via Redis. Achieved 99.9% uptime."
    )
    
    # Education
    doc.add_heading("Education", level=1)
    doc.add_paragraph("B.S. in Computer Science | Stanford University | 2017 - 2021")
    
    doc.save(filepath)


def create_frontend_resume(filepath: str):
    doc = docx.Document()
    
    # Title
    doc.add_heading("Alex Webb", level=0)
    doc.add_paragraph("alex.webb@example.com | +1-202-555-0189 | New York, NY")
    
    # Summary
    doc.add_heading("Professional Summary", level=1)
    doc.add_paragraph(
        "Creative Frontend Engineer with 4 years of experience building modern, responsive, "
        "and visually stunning user interfaces. Expert in React ecosystem, custom animations, and CSS layouts."
    )
    
    # Skills
    doc.add_heading("Technical Skills", level=1)
    doc.add_paragraph("Languages: JavaScript, TypeScript, HTML, CSS, SQL")
    doc.add_paragraph("Frameworks & UI: React, Next.js, Angular, JQuery, Bootstrap, Tailwind")
    doc.add_paragraph("State & API: Redux, GraphQL, REST API, Axios")
    doc.add_paragraph("Tools & Workflow: Git, npm, Webpack, Docker, Vercel")
    
    # Experience
    doc.add_heading("Work Experience", level=1)
    p1 = doc.add_paragraph()
    p1.add_run("Frontend Developer | Creative Studio | 2022 - Present\n").bold = True
    p1.add_run(
        "• Spearheaded rewrite of company web portal into Next.js and React, improving page load speeds by 45%.\n"
        "• Implemented responsive glassmorphism web panels and charts using Tailwind CSS.\n"
        "• Integrated GraphQL queries and APIs, fetching real-time database dashboard elements.\n"
        "• Programmed unit tests for UI components, boosting frontend test coverage to 85%."
    )
    
    p2 = doc.add_paragraph()
    p2.add_run("UI Specialist | Web Builders Inc | 2020 - 2022\n").bold = True
    p2.add_run(
        "• Developed interactive dashboards using React and Bootstrap, utilizing Plotly chart modules.\n"
        "• Collaborated with design teams to translate Figma mockups into pixel-perfect CSS components."
    )
    
    # Projects
    doc.add_heading("Personal Projects", level=1)
    p3 = doc.add_paragraph()
    p3.add_run("Portfolio Platform | React, Tailwind, Vercel\n").bold = True
    p3.add_run(
        "• Designed and deployed a modular portfolio platform for artists, utilizing custom CSS layouts. "
        "Hosted on Vercel with 10k monthly visitors."
    )
    
    # Education
    doc.add_heading("Education", level=1)
    doc.add_paragraph("B.S. in Software Engineering | Rochester Institute of Technology | 2016 - 2020")
    
    doc.save(filepath)


def create_datascience_resume(filepath: str):
    doc = docx.Document()
    
    # Title
    doc.add_heading("Sarah Metric", level=0)
    doc.add_paragraph("sarah.metric@example.com | +1-202-555-0199 | Austin, TX")
    
    # Summary
    doc.add_heading("Professional Summary", level=1)
    doc.add_paragraph(
        "Data Scientist and ML Developer with 3+ years of experience analyzing massive "
        "datasets, creating predictive models, and deploying automated algorithms. Skilled in statistical "
        "modeling, natural language processing, and neural networks."
    )
    
    # Skills
    doc.add_heading("Technical Skills", level=1)
    doc.add_paragraph("Languages: Python, R, SQL, C++")
    doc.add_paragraph("ML Libraries: TensorFlow, PyTorch, Keras, Scikit-Learn")
    doc.add_paragraph("Data Analysis: Pandas, NumPy, Spark, Hadoop")
    doc.add_paragraph("Visualizations: Plotly, Tableau, PowerBI, Matplotlib")
    doc.add_paragraph("Cloud & Orchestration: AWS, Airflow, Docker, Git")
    
    # Experience
    doc.add_heading("Work Experience", level=1)
    p1 = doc.add_paragraph()
    p1.add_run("Data Scientist | Analytics Systems | 2023 - Present\n").bold = True
    p1.add_run(
        "• Created a predictive model using Scikit-Learn that forecast customer churn with 92% accuracy, helping save $50k in customer lifetime value.\n"
        "• Designed NLP algorithms parsing unstructured comments using PyTorch, identifying critical service anomalies.\n"
        "• Built automated pipelines in Airflow to process 10M+ daily rows from PostgreSQL to Snowflake."
    )
    
    p2 = doc.add_paragraph()
    p2.add_run("ML Associate | Data Metrics Inc | 2021 - 2023\n").bold = True
    p2.add_run(
        "• Developed computer vision classification tools using TensorFlow and OpenCV.\n"
        "• Designed and optimized SQL queries, aggregating weekly data for executive reports in Tableau."
    )
    
    # Projects
    doc.add_heading("Personal Projects", level=1)
    p3 = doc.add_paragraph()
    p3.add_run("Stock Analyzer | Python, Pandas, TensorFlow\n").bold = True
    p3.add_run(
        "• Built a stock price prediction dashboard in Python using Pandas and TensorFlow LSTM models, "
        "visualizing predictions with Plotly. Achievements include 88% directional accuracy."
    )
    
    # Education
    doc.add_heading("Education", level=1)
    doc.add_paragraph("M.S. in Data Science | University of Texas at Austin | 2019 - 2021")
    
    doc.save(filepath)


def generate_all_samples():
    # Make directory if not exists
    os.makedirs("sample_data", exist_ok=True)
    
    # Generate resumes
    create_backend_resume("sample_data/sample_resume_backend.docx")
    create_frontend_resume("sample_data/sample_resume_frontend.docx")
    create_datascience_resume("sample_data/sample_resume_data_science.docx")
    
    # Generate Job Descriptions
    backend_jd = """We are looking for a Senior Backend Engineer to join our core API team.
Requirements:
- Strong programming skills in Python and SQL.
- Extensive experience building REST APIs using FastAPI, Django, or Flask.
- Knowledge of relational databases like PostgreSQL or MySQL.
- Experience containerizing services with Docker and deploying to AWS cloud networks.
- Familiarity with CI/CD, Git, unit testing, and agile scrum practices.
- Excellent system design and microservices architecture skills."""
    
    frontend_jd = """We are seeking a creative Frontend Engineer to build beautiful and responsive web applications.
Requirements:
- Proficiency in JavaScript, TypeScript, HTML, and CSS.
- Extensive experience with React and Next.js framework ecosystems.
- Ability to create responsive, stunning layouts using Tailwind CSS or Bootstrap.
- Experience integrating REST APIs and GraphQL queries.
- Version control skills using Git and automated npm packaging workflows."""
    
    data_science_jd = """We are hiring a Data Scientist to help us build intelligent predictive models.
Requirements:
- Deep experience in Python programming and SQL data aggregation.
- Practical experience with Machine Learning libraries: Scikit-Learn, TensorFlow, or PyTorch.
- Skilled in using Pandas, NumPy, and Spark for big data pipelines.
- Proficient in building interactive charts and reports using Plotly, Tableau, or PowerBI.
- Knowledge of cloud data infrastructure (AWS) and workflow schedules (Airflow)."""
    
    with open("sample_data/sample_jd_backend.txt", "w", encoding="utf-8") as f:
        f.write(backend_jd)
        
    with open("sample_data/sample_jd_frontend.txt", "w", encoding="utf-8") as f:
        f.write(frontend_jd)
        
    with open("sample_data/sample_jd_data_science.txt", "w", encoding="utf-8") as f:
        f.write(data_science_jd)
        
    print("Sample data generated successfully!")


if __name__ == "__main__":
    generate_all_samples()
