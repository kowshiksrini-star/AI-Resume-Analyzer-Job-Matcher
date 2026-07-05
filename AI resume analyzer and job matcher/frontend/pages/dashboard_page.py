import os
import pandas as pd
import requests
import streamlit as st
from frontend.components.cards import render_glass_card, render_metric_cards, render_skill_badges
from frontend.components.charts import (
    render_gauge_chart,
    render_radar_chart,
    render_skills_pie_chart,
    render_keyword_bar_chart,
    render_comparison_chart
)

API_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000/api/v1")


def perform_single_analysis(file, job_title: str, company: str, jd: str, headers: dict) -> dict:
    """Send upload request to FastAPI backend and return analysis dictionary."""
    files = {"resume": (file.name, file.getvalue(), file.type)}
    data = {"job_title": job_title, "company": company, "job_description": jd}
    
    response = requests.post(f"{API_URL}/analyze", headers=headers, files=files, data=data)
    if response.status_code == 201:
        return response.json()
    else:
        err_msg = response.json().get("detail", "Error during analysis.")
        raise Exception(err_msg)


def render_dashboard_page() -> None:
    """Render the main analyzer inputs and detailed report panels."""
    st.markdown('<h1 style="color: #6C5CE7;">🎯 AI Resume Analyzer & Job Matcher</h1>', unsafe_allow_html=True)
    st.write("Upload one or more PDF/DOCX resumes, paste a Job Description, and evaluate candidates.")
    
    headers = {"Authorization": f"Bearer {st.session_state.get('token')}"}
    
    # 1. Inputs Section
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Job Details")
    
    col1, col2 = st.columns(2)
    with col1:
        job_title = st.text_input("Target Job Title", value="Python Backend Engineer", key="jd_title")
    with col2:
        company = st.text_input("Target Company", value="Tech Corp", key="jd_company")
        
    job_description = st.text_area(
        "Job Description (Requirements)",
        value="Looking for a Python Developer experienced with FastAPI, SQL databases, and Docker containerization. Relational database skills are critical.",
        height=150,
        key="jd_desc"
    )
    
    st.subheader("Candidate Resume(s)")
    uploaded_files = st.file_uploader(
        "Upload Resume (PDF or DOCX format)",
        type=["pdf", "docx"],
        accept_multiple_files=True,
        key="resumes_uploader"
    )
    
    analyze_btn = st.button("🔥 Run AI Matcher", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 2. Trigger Analysis
    if analyze_btn:
        if not uploaded_files:
            st.warning("Please upload at least one Resume document to proceed.")
            return
        if not job_title or not company or not job_description:
            st.warning("Please fill out the Job Title, Company, and Job Description fields.")
            return
            
        # Clear previous run results from session state
        st.session_state.pop("latest_analysis", None)
        st.session_state.pop("comparison_results", None)
        
        # Scenario A: Multiple Resumes comparison
        if len(uploaded_files) > 1:
            comparison_list = []
            
            with st.spinner(f"Analyzing {len(uploaded_files)} Resumes... Please wait."):
                for file in uploaded_files:
                    try:
                        res = perform_single_analysis(file, job_title, company, job_description, headers)
                        res_details = res["analysis_results"]
                        parsed_profile = res["resume"]["parsed_data"]
                        candidate = parsed_profile.get("name") or file.name
                        
                        comparison_list.append({
                            "id": res["id"],
                            "Candidate": candidate,
                            "Filename": file.name,
                            "Match Score (%)": res["match_score"],
                            "ATS Score (/100)": res["ats_score"],
                            "Matching Skills": len(res_details.get("matching_skills", [])),
                            "Missing Skills": len(res_details.get("missing_skills", [])),
                            "Email": parsed_profile.get("email") or "N/A"
                        })
                    except Exception as e:
                        st.error(f"Error analyzing {file.name}: {str(e)}")
            
            if comparison_list:
                st.session_state["comparison_results"] = comparison_list
                st.success("All resumes analyzed successfully!")
                
        # Scenario B: Single Resume detailed breakdown
        else:
            file = uploaded_files[0]
            with st.spinner("Analyzing resume structure and computing vector similarity..."):
                try:
                    res = perform_single_analysis(file, job_title, company, job_description, headers)
                    st.session_state["latest_analysis"] = res
                    st.success("Analysis report compiled!")
                except Exception as e:
                    st.error(f"Failed to analyze resume: {str(e)}")
                    
    # 3. Render Results Panels
    # A. Display Comparison Results
    if st.session_state.get("comparison_results"):
        results = st.session_state.get("comparison_results")
        df = pd.DataFrame(results)
        
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📊 Candidates Comparison Matrix")
        
        # Display side-by-side comparative Plotly chart
        comparison_fig = render_comparison_chart(df)
        st.plotly_chart(comparison_fig, use_container_width=True)
        
        # Display comparison table
        st.dataframe(
            df[["Candidate", "Filename", "Match Score (%)", "ATS Score (/100)", "Matching Skills", "Missing Skills", "Email"]],
            use_container_width=True,
            hide_index=True
        )
        
        st.info("💡 Tip: Click on 'Match History' in the sidebar to review detailed question logs and download cover letters for each candidate.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    # B. Display Single Detailed Analysis
    elif st.session_state.get("latest_analysis"):
        a = st.session_state.get("latest_analysis")
        res_id = a["id"]
        res_details = a["analysis_results"]
        metrics = res_details["metrics"]
        parsed_resume = a["resume"]["parsed_data"]
        
        # Metric highlights row
        render_metric_cards(a["match_score"], a["ats_score"], metrics["completeness_score"])
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Plotly charts row
        st.subheader("📈 Interactive Visualizations")
        col1, col2 = st.columns(2)
        
        with col1:
            gauge_fig = render_gauge_chart(a["ats_score"])
            st.plotly_chart(gauge_fig, use_container_width=True)
            
        with col2:
            radar_metrics = {
                "Match Similarity": a["match_score"],
                "Skill Alignment": metrics["skill_coverage"],
                "Completeness": metrics["completeness_score"],
                "Word Count Score": min(100.0, max(20.0, (metrics["word_count"] / 600) * 100)),
                "Sentence Structure": min(100.0, max(10.0, (metrics["sentence_count"] / 25) * 100))
            }
            radar_fig = render_radar_chart(radar_metrics)
            st.plotly_chart(radar_fig, use_container_width=True)
            
        col3, col4 = st.columns(2)
        with col3:
            st.write("##### Skill Coverage Breakdown")
            pie_fig = render_skills_pie_chart(
                len(res_details["matching_skills"]),
                len(res_details["missing_skills"])
            )
            st.plotly_chart(pie_fig, use_container_width=True)
            
        with col4:
            st.write("##### Keyword Density (Resume Top Words)")
            bar_fig = render_keyword_bar_chart(metrics["keyword_density"])
            st.plotly_chart(bar_fig, use_container_width=True)
            
        # Skill Tags Badges
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("💡 Technical Skills Alignment")
        
        st.write("##### Matching Skills (Found in Resume & Job)")
        render_skill_badges(res_details["matching_skills"], is_matching=True)
        
        st.write("##### Missing Skills (Job requirements missing on Resume)")
        render_skill_badges(res_details["missing_skills"], is_matching=False)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Improvement Checklist
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("✅ ATS Compliance Checklist")
        checklist = res_details["checklist"]
        for item, status in checklist.items():
            icon = "🟢 Passed" if status else "🔴 Missing"
            st.write(f"- **{item}**: {icon}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Feedback Panel
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("📝 Actionable Feedback Reports")
        
        c1, c2 = st.columns(2)
        with c1:
            st.write("##### Strengths")
            for strength in res_details["strengths"]:
                st.write(f"- ✅ {strength}")
            if not res_details["strengths"]:
                st.write("No major strengths identified.")
                
        with c2:
            st.write("##### Weaknesses & Improvement Recommendations")
            for suggestion in res_details["suggestions"]:
                st.write(f"- 🔧 {suggestion}")
            if not res_details["suggestions"]:
                st.write("Perfect resume formatting! No suggestions.")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # AI Interview Questions
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("💬 AI Technical Interview Simulator")
        st.write("Suggested practice questions categorized by difficulty level:")
        
        questions = a["interview_questions"]
        q_tab1, q_tab2, q_tab3 = st.tabs(["🟢 Easy", "🟡 Medium", "🔴 Hard"])
        with q_tab1:
            for q in questions["easy"]:
                st.write(f"- {q}")
        with q_tab2:
            for q in questions["medium"]:
                st.write(f"- {q}")
        with q_tab3:
            for q in questions["hard"]:
                st.write(f"- {q}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Cover Letter
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("✉️ Dynamic Cover Letter Generator")
        st.text_area("Generated Cover Letter", value=a["cover_letter"], height=250)
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Exports Download Button Panel
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("💾 Export Alignment Reports")
        
        # Trigger downloads from FastAPI
        exp1, exp2, exp3 = st.columns(3)
        with exp1:
            try:
                res_pdf = requests.get(f"{API_URL}/analysis/{res_id}/export?format=pdf", headers=headers)
                if res_pdf.status_code == 200:
                    st.download_button(
                        "Download PDF Report",
                        data=res_pdf.content,
                        file_name=f"resume_report_{res_id}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
            except Exception:
                st.button("PDF download unavailable", disabled=True)
                
        with exp2:
            try:
                res_csv = requests.get(f"{API_URL}/analysis/{res_id}/export?format=csv", headers=headers)
                if res_csv.status_code == 200:
                    st.download_button(
                        "Download CSV Summary",
                        data=res_csv.content,
                        file_name=f"resume_summary_{res_id}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
            except Exception:
                st.button("CSV download unavailable", disabled=True)
                
        with exp3:
            try:
                res_json = requests.get(f"{API_URL}/analysis/{res_id}/export?format=json", headers=headers)
                if res_json.status_code == 200:
                    st.download_button(
                        "Download Raw JSON",
                        data=res_json.content,
                        file_name=f"resume_data_{res_id}.json",
                        mime="application/json",
                        use_container_width=True
                    )
            except Exception:
                st.button("JSON download unavailable", disabled=True)
                
        st.markdown('</div>', unsafe_allow_html=True)
