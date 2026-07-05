import streamlit as st
from typing import List


def render_glass_card(title: str, body_content: str) -> None:
    """Render a container with glassmorphic styling and visual titles."""
    card_html = f"""
    <div class="glass-card">
        <h4 style="color:#FFFFFF; margin-top:0; margin-bottom:12px; font-weight:600;">{title}</h4>
        <div style="font-size:14px; line-height:1.6; color:#E6E6FA;">{body_content}</div>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)


def render_metric_cards(match_score: float, ats_score: float, completeness: float) -> None:
    """Render horizontal rows of three glassmorphic metric summary panels."""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-container" style="background: rgba(108, 92, 231, 0.05); border: 1px solid rgba(108, 92, 231, 0.2);">
            <div class="metric-title">Job Match Score</div>
            <div class="metric-value" style="color:#a29bfe;">{match_score}%</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="metric-container" style="background: rgba(46, 204, 113, 0.05); border: 1px solid rgba(46, 204, 113, 0.2);">
            <div class="metric-title">ATS Core Score</div>
            <div class="metric-value" style="color:#2ecc71;">{ats_score}/100</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="metric-container" style="background: rgba(235, 94, 40, 0.05); border: 1px solid rgba(235, 94, 40, 0.2);">
            <div class="metric-title">Completeness</div>
            <div class="metric-value" style="color:#eb5e28;">{completeness}%</div>
        </div>
        """, unsafe_allow_html=True)


def render_skill_badges(skills: List[str], is_matching: bool = True) -> None:
    """Convert an array of skills into colored inline bubble badges."""
    badge_class = "skill-match" if is_matching else "skill-missing"
    
    if not skills:
        st.write("No skills identified in this category.")
        return
        
    badges_html = "".join([f'<span class="skill-badge {badge_class}">{s}</span>' for s in skills])
    st.markdown(f'<div class="badge-container">{badges_html}</div>', unsafe_allow_html=True)
