import os
import json
import pandas as pd
import requests
import streamlit as st
from frontend.components.cards import render_glass_card, render_metric_cards, render_skill_badges
from frontend.components.charts import (
    render_gauge_chart,
    render_radar_chart,
    render_skills_pie_chart,
    render_keyword_bar_chart
)

API_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000/api/v1")


def render_analysis_report_detail(a: dict, headers: dict) -> None:
    """Shared visual detail layout for rendering an individual historical analysis."""
    res_id = a["id"]
    res_details = a["analysis_results"]
    metrics = res_details["metrics"]
    
    # 1. Score cards
    render_metric_cards(a["match_score"], a["ats_score"], metrics["completeness_score"])
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 2. Charts panel
    st.subheader("📈 Evaluation Graphs")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(render_gauge_chart(a["ats_score"]), use_container_width=True)
    with c2:
        radar_metrics = {
            "Match Similarity": a["match_score"],
            "Skill Alignment": metrics["skill_coverage"],
            "Completeness": metrics["completeness_score"],
            "Word Count Score": min(100.0, max(20.0, (metrics["word_count"] / 600) * 100)),
            "Sentence Structure": min(100.0, max(10.0, (metrics["sentence_count"] / 25) * 100))
        }
        st.plotly_chart(render_radar_chart(radar_metrics), use_container_width=True)
        
    c3, c4 = st.columns(2)
    with c3:
        st.write("##### Skill Coverage Breakdown")
        st.plotly_chart(render_skills_pie_chart(
            len(res_details["matching_skills"]),
            len(res_details["missing_skills"])
        ), use_container_width=True)
    with c4:
        st.write("##### Keyword Density (Resume Top Words)")
        st.plotly_chart(render_keyword_bar_chart(metrics["keyword_density"]), use_container_width=True)
        
    # 3. Skill Tags Badges
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("💡 Technical Skills Alignment")
    st.write("##### Matching Skills")
    render_skill_badges(res_details["matching_skills"], is_matching=True)
    st.write("##### Missing Skills")
    render_skill_badges(res_details["missing_skills"], is_matching=False)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 4. Improvement Checklist
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("✅ ATS Compliance Checklist")
    checklist = res_details["checklist"]
    for item, status in checklist.items():
        icon = "🟢 Passed" if status else "🔴 Missing"
        st.write(f"- **{item}**: {icon}")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 5. Feedback Panel
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("📝 Actionable Feedback Reports")
    col_str, col_sug = st.columns(2)
    with col_str:
        st.write("##### Strengths")
        for str_item in res_details["strengths"]:
            st.write(f"- ✅ {str_item}")
        if not res_details["strengths"]:
            st.write("No major strengths identified.")
    with col_sug:
        st.write("##### Suggestions & Recommendations")
        for suggestion in res_details["suggestions"]:
            st.write(f"- 🔧 {suggestion}")
        if not res_details["suggestions"]:
            st.write("Perfect resume formatting! No suggestions.")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 6. AI Interview Questions
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("💬 AI Technical Interview Simulator")
    st.write("Practice questions generated for this profile:")
    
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
    
    # 7. Cover Letter
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("✉️ Dynamic Cover Letter")
    st.text_area("Tailored Cover Letter Text", value=a["cover_letter"], height=250, key=f"cl_ta_{res_id}")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 8. Download Panel
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("💾 Export Alignment Reports")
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
                    key=f"dl_pdf_{res_id}",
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
                    key=f"dl_csv_{res_id}",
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
                    key=f"dl_json_{res_id}",
                    use_container_width=True
                )
        except Exception:
            st.button("JSON download unavailable", disabled=True)
    st.markdown('</div>', unsafe_allow_html=True)


def render_history_page() -> None:
    """Render Search, Filters, and detailed history records review panel."""
    st.markdown('<h1 style="color: #6C5CE7;">📜 Analysis Match History</h1>', unsafe_allow_html=True)
    st.write("Browse and manage past candidate evaluations, resume comparisons, and cover letters.")
    
    headers = {"Authorization": f"Bearer {st.session_state.get('token')}"}
    
    # 1. Filters UI panel
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Filter and Search History")
    
    c1, c2 = st.columns(2)
    with c1:
        search_query = st.text_input("Search (Candidate, Job, Company)", value="")
    with c2:
        ats_filter = st.slider("Minimum ATS Score", min_value=0, max_value=100, value=0)
        
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 2. Fetch history from API
    params = {}
    if search_query:
        params["search"] = search_query
    if ats_filter > 0:
        params["ats_score_min"] = ats_filter
        
    with st.spinner("Fetching matches history..."):
        try:
            response = requests.get(f"{API_URL}/history", headers=headers, params=params)
            if response.status_code == 200:
                history_list = response.json()
            else:
                st.error("Failed to retrieve matching history.")
                return
        except Exception as e:
            st.error(f"Backend Server Unreachable: {str(e)}")
            return
            
    if not history_list:
        st.info("No matching records found. Use the 'Analyzer Dashboard' to run a new evaluation!")
        return
        
    # Translate list of records into selectbox options
    options = []
    option_mapping = {}
    
    for item in history_list:
        date_str = pd.to_datetime(item["created_at"]).strftime("%Y-%m-%d %H:%M")
        name = item["candidate_name"] or "Candidate"
        label = f"[{date_str}] {name} - {item['job_title']} at {item['company']} (Match: {item['match_score']}%, ATS: {item['ats_score']})"
        options.append(label)
        option_mapping[label] = item["id"]
        
    # 3. History Selector dropdown
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Select Record to Inspect")
    selected_option = st.selectbox("Choose analysis", options, index=0)
    selected_id = option_mapping[selected_option]
    
    # Delete Button trigger
    if st.button("🗑️ Delete Selected Analysis", type="secondary", use_container_width=True):
        with st.spinner("Deleting record..."):
            try:
                del_response = requests.delete(f"{API_URL}/analysis/{selected_id}", headers=headers)
                if del_response.status_code == 200:
                    st.success("Record deleted successfully!")
                    st.rerun()
                else:
                    st.error("Failed to delete record.")
            except Exception as e:
                st.error(f"Error communicating deletion: {str(e)}")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 4. Fetch and render individual details
    with st.spinner("Loading detailed analysis profile..."):
        try:
            res_details = requests.get(f"{API_URL}/analysis/{selected_id}", headers=headers)
            if res_details.status_code == 200:
                render_analysis_report_detail(res_details.json(), headers)
            else:
                st.error("Could not fetch detailed evaluation metrics.")
        except Exception as e:
            st.error(f"Error loading details: {str(e)}")
