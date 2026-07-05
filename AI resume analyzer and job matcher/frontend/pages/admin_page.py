import os
import pandas as pd
import requests
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

API_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000/api/v1")


def render_admin_page() -> None:
    """Render aggregate system statistics, timelines, and skills distributions."""
    st.markdown('<h1 style="color: #6C5CE7;">📊 Administrative Analytics Dashboard</h1>', unsafe_allow_html=True)
    st.write("Aggregated system utilization, match metrics, and identified skills gaps.")
    
    headers = {"Authorization": f"Bearer {st.session_state.get('token')}"}
    
    # 1. Fetch Stats from backend
    with st.spinner("Compiling database aggregations..."):
        try:
            response = requests.get(f"{API_URL}/stats", headers=headers)
            if response.status_code == 200:
                stats = response.json()
            else:
                st.error("Failed to retrieve statistics from backend.")
                return
        except Exception as e:
            st.error(f"Backend Server Unreachable: {str(e)}")
            return
            
    # 2. Render Scoreboards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class="metric-container" style="background: rgba(108,92,231,0.05); border:1px solid rgba(108,92,231,0.2);">
            <div class="metric-title">Total Resumes</div>
            <div class="metric-value">{stats['total_resumes']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-container" style="background: rgba(108,92,231,0.05); border:1px solid rgba(108,92,231,0.2);">
            <div class="metric-title">Target Jobs</div>
            <div class="metric-value">{stats['total_jobs']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="metric-container" style="background: rgba(46,204,113,0.05); border:1px solid rgba(46,204,113,0.2);">
            <div class="metric-title">Avg Match Score</div>
            <div class="metric-value" style="color:#2ecc71;">{stats['average_match_score']}%</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="metric-container" style="background: rgba(46,204,113,0.05); border:1px solid rgba(46,204,113,0.2);">
            <div class="metric-title">Avg ATS Score</div>
            <div class="metric-value" style="color:#2ecc71;">{stats['average_ats_score']}/100</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    # 3. Daily Analysis Timeline Chart
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("📈 Daily Matching Operations Volume")
    daily_data = stats["daily_analysis_count"]
    
    if daily_data:
        df_daily = pd.DataFrame(daily_data)
        fig_daily = px.area(
            df_daily,
            x="date",
            y="count",
            labels={"date": "Date", "count": "Analysis Count"},
            color_discrete_sequence=["#6C5CE7"]
        )
        fig_daily.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font={"color": "#FFFFFF"},
            xaxis=dict(color="#FFFFFF", gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(color="#FFFFFF", gridcolor="rgba(255,255,255,0.05)")
        )
        st.plotly_chart(fig_daily, use_container_width=True)
    else:
        st.info("No matching timeline records logged yet.")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 4. Top Skills vs. Missing Skills Charts
    col_l, col_r = st.columns(2)
    
    with col_l:
        st.markdown('<div class="glass-card" style="height:380px;">', unsafe_allow_html=True)
        st.subheader("💡 Top Skills in Resume Database")
        skills_data = stats["top_skills"]
        
        if skills_data:
            df_skills = pd.DataFrame(skills_data)
            fig_skills = px.bar(
                df_skills,
                x="count",
                y="skill",
                orientation="h",
                color_discrete_sequence=["#2ECC71"]
            )
            fig_skills.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "#FFFFFF"},
                xaxis=dict(color="#FFFFFF", gridcolor="rgba(255,255,255,0.05)"),
                yaxis=dict(color="#FFFFFF", gridcolor="rgba(0,0,0,0)", categoryorder="total ascending")
            )
            st.plotly_chart(fig_skills, use_container_width=True)
        else:
            st.info("No skills frequencies logged.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_r:
        st.markdown('<div class="glass-card" style="height:380px;">', unsafe_allow_html=True)
        st.subheader("🔍 Top Missing Skills (Skill Gaps)")
        missing_data = stats["top_missing_skills"]
        
        if missing_data:
            df_missing = pd.DataFrame(missing_data)
            fig_missing = px.bar(
                df_missing,
                x="count",
                y="skill",
                orientation="h",
                color_discrete_sequence=["#EB5E28"]
            )
            fig_missing.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font={"color": "#FFFFFF"},
                xaxis=dict(color="#FFFFFF", gridcolor="rgba(255,255,255,0.05)"),
                yaxis=dict(color="#FFFFFF", gridcolor="rgba(0,0,0,0)", categoryorder="total ascending")
            )
            st.plotly_chart(fig_missing, use_container_width=True)
        else:
            st.info("No missing skills logged.")
        st.markdown('</div>', unsafe_allow_html=True)
