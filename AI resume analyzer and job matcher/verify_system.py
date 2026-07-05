import os
import sys
from fastapi.testclient import TestClient

# Add workspace directory to path to resolve backend modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.app.main import app
from backend.app.database.session import SessionLocal, init_db
from backend.app.models.user import User

client = TestClient(app)


def verify_system_flow() -> bool:
    print("====================================================")
    print("Starting AI Resume Analyzer and Job Matcher Verification")
    print("====================================================")
    
    # 1. Initialize DB
    print("\n[Step 1/8] Initializing SQLite database...")
    init_db()
    db = SessionLocal()
    try:
        # Check that connection works
        demo_user = db.query(User).filter(User.username == "demo_user").first()
        status_text = "Found" if demo_user else "Created on startup"
        print(f"[SUCCESS] Database connected successfully! Default demo user status: {status_text}")
    except Exception as e:
        print(f"[ERROR] Database connection failed: {str(e)}")
        return False
    finally:
        db.close()
        
    # 2. Health check
    print("\n[Step 2/8] Testing health check API endpoint...")
    response = client.get("/health")
    if response.status_code == 200 and response.json()["status"] == "online":
        print(f"[SUCCESS] Health check passed: {response.json()}")
    else:
        print(f"[ERROR] Health check failed: {response.text}")
        return False
        
    # 3. Create test account
    print("\n[Step 3/8] Testing user signup API...")
    signup_payload = {
        "username": "verification_user",
        "email": "verify@example.com",
        "password": "password123"
    }
    
    # Delete test user if already exists to ensure repeatability
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == "verification_user").first()
        if existing:
            db.delete(existing)
            db.commit()
    finally:
        db.close()
        
    signup_res = client.post("/api/v1/auth/signup", json=signup_payload)
    if signup_res.status_code == 201:
        print("[SUCCESS] User signup completed successfully!")
    else:
        print(f"[ERROR] Signup failed: {signup_res.text}")
        return False
        
    # 4. Token authorization login
    print("\n[Step 4/8] Testing user login and token generation...")
    login_res = client.post("/api/v1/auth/token", data={"username": "verification_user", "password": "password123"})
    if login_res.status_code == 200:
        token = login_res.json()["access_token"]
        print("[SUCCESS] Login token acquired successfully!")
        headers = {"Authorization": f"Bearer {token}"}
    else:
        print(f"[ERROR] Login failed: {login_res.text}")
        return False
        
    # 5. File upload similarity match
    print("\n[Step 5/8] Testing resume file parsing and match algorithms...")
    resume_path = "sample_data/sample_resume_backend.docx"
    jd_path = "sample_data/sample_jd_backend.txt"
    
    if not os.path.exists(resume_path) or not os.path.exists(jd_path):
        print("[ERROR] Sample files not found. Run generate_samples.py first.")
        return False
        
    with open(resume_path, "rb") as f_res, open(jd_path, "r", encoding="utf-8") as f_jd:
        jd_text = f_jd.read()
        files = {"resume": (os.path.basename(resume_path), f_res, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        data = {
            "job_title": "Senior Python Backend Engineer",
            "company": "FastAPI Innovations",
            "job_description": jd_text
        }
        
        analyze_res = client.post("/api/v1/analyze", headers=headers, files=files, data=data)
        
    if analyze_res.status_code == 201:
        analysis = analyze_res.json()
        print(f"[SUCCESS] Analysis complete! Match Score: {analysis['match_score']}%, ATS Score: {analysis['ats_score']}/100")
        analysis_id = analysis["id"]
    else:
        print(f"[ERROR] Analysis endpoint failed: {analyze_res.text}")
        return False
        
    # 6. Retrieve history
    print("\n[Step 6/8] Testing history retrieval and filters...")
    hist_res = client.get("/api/v1/history", headers=headers)
    if hist_res.status_code == 200 and len(hist_res.json()) > 0:
        print(f"[SUCCESS] History fetch passed! Identified candidate: {hist_res.json()[0]['candidate_name']}")
    else:
        print(f"[ERROR] History retrieval failed: {hist_res.text}")
        return False
        
    # 7. Aggregate stats dashboard query
    print("\n[Step 7/8] Testing dashboard stats query API...")
    stats_res = client.get("/api/v1/stats", headers=headers)
    if stats_res.status_code == 200:
        print(f"[SUCCESS] Stats query passed: {stats_res.json()}")
    else:
        print(f"[ERROR] Stats query failed: {stats_res.text}")
        return False
        
    # 8. Clean up deletion
    print("\n[Step 8/8] Testing database deletion cascading...")
    del_res = client.delete(f"/api/v1/analysis/{analysis_id}", headers=headers)
    if del_res.status_code == 200 and del_res.json()["success"]:
        print("[SUCCESS] Record deletion cleanup completed successfully!")
    else:
        print(f"[ERROR] Deletion cleanup failed: {del_res.text}")
        return False
        
    print("\n====================================================")
    print("Verification Complete: All systems functioning 100%!")
    print("====================================================")
    return True


if __name__ == "__main__":
    success = verify_system_flow()
    sys.exit(0 if success else 1)
