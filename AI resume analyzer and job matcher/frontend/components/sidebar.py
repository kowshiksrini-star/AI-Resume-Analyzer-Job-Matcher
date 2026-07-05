import streamlit as st


def render_sidebar() -> None:
    """Render the navigation panel, session status, and app details in the sidebar."""
    st.sidebar.markdown("""
    <div style="text-align: center; padding: 15px 0;">
        <h2 style="color: #6C5CE7; margin-bottom: 0; font-weight: 700; font-size: 24px;">AI Matcher</h2>
        <div style="color: #A29BFE; font-size: 11px; text-transform: uppercase; letter-spacing: 2px;">Resume Optimization</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("App Sections")
    
    pages = {
        "dashboard": "🎯 Analyzer Dashboard",
        "history": "📜 Match History",
        "admin": "📊 Admin Analytics"
    }
    
    # Initialize page if not present
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "dashboard"
        
    # Navigation Buttons
    for key, label in pages.items():
        # Highlight active page button using style tweaks if possible, or just standard buttons
        is_active = st.session_state["current_page"] == key
        btn_label = f"▸ {label}" if is_active else label
        
        if st.sidebar.button(btn_label, key=f"nav_btn_{key}", use_container_width=True):
            st.session_state["current_page"] = key
            st.rerun()
            
    st.sidebar.markdown("---")
    
    # Session Details
    if st.session_state.get("token"):
        st.sidebar.info(f"👤 Logged in: **{st.session_state.get('username')}**")
        
        st.sidebar.markdown("<br>", unsafe_allow_html=True)
        if st.sidebar.button("🔓 Sign Out", key="sidebar_logout", use_container_width=True):
            # Clear credentials and refresh
            st.session_state.clear()
            st.rerun()
    else:
        st.sidebar.warning("⚠️ Unauthenticated session")
        
    st.sidebar.markdown("<br><br>", unsafe_allow_html=True)
    st.sidebar.markdown("""
    <div style="font-size: 10px; text-align: center; color: rgba(255,255,255,0.3);">
        AI Resume Analyzer & Job Matcher<br>
        v1.0.0 &bull; Release 2026
    </div>
    """, unsafe_allow_html=True)
