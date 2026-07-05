import os
import sys
import streamlit as st

# 1. Set page configurations
st.set_page_config(
    page_title="AI Resume Analyzer & Job Matcher",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ensure the workspace root is in sys.path to resolve 'frontend' package imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 2. Inject CSS theme styles
css_path = os.path.join(os.path.dirname(__file__), "assets", "style.css")
if os.path.exists(css_path):
    with open(css_path, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# 3. Router logic
from frontend.components.sidebar import render_sidebar
from frontend.pages.auth_page import render_auth_page
from frontend.pages.dashboard_page import render_dashboard_page
from frontend.pages.history_page import render_history_page
from frontend.pages.admin_page import render_admin_page

# Check for session token
if not st.session_state.get("token"):
    # Redirect to authentication gate
    render_auth_page()
else:
    # Render common sidebar navigation
    render_sidebar()
    
    # Route main panel body
    current_page = st.session_state.get("current_page", "dashboard")
    
    if current_page == "dashboard":
        render_dashboard_page()
    elif current_page == "history":
        render_history_page()
    elif current_page == "admin":
        render_admin_page()
    else:
        st.error("Page routing error. Page does not exist.")
