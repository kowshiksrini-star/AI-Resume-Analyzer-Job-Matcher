import os
import requests
import streamlit as st

API_URL = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000/api/v1")


def render_auth_page() -> None:
    """Render tabbed visual dialogs for logging in or signing up a user account."""
    st.markdown("""
    <div style="text-align: center; margin-top: 40px; margin-bottom: 20px;">
        <h1 style="color: #6C5CE7; font-weight: 800; font-size: 38px; margin-bottom: 5px;">AI Resume Matcher</h1>
        <p style="color: #A29BFE; font-size: 15px;">Analyze. Optimize. Match. Land Your Dream Technical Role.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Outer glass box
    st.markdown('<div class="glass-card" style="max-width: 500px; margin: 0 auto;">', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["🔑 Sign In", "📝 Create Account"])
    
    # SIGN IN TAB
    with tab1:
        st.subheader("Login Credentials")
        login_username = st.text_input("Username", key="login_username_input")
        login_password = st.text_input("Password", type="password", key="login_password_input")
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Access Dashboard", key="login_submit_btn", use_container_width=True):
            if not login_username or not login_password:
                st.error("Please fill in both username and password fields.")
            else:
                with st.spinner("Authenticating credentials..."):
                    try:
                        # OAuth2 expects form-data payload (username & password keys)
                        payload = {"username": login_username, "password": login_password}
                        response = requests.post(f"{API_URL}/auth/token", data=payload)
                        
                        if response.status_code == 200:
                            res_data = response.json()
                            st.session_state["token"] = res_data["access_token"]
                            st.session_state["username"] = login_username
                            st.session_state["current_page"] = "dashboard"
                            st.success("Successfully logged in! Redirecting...")
                            st.rerun()
                        else:
                            err_detail = response.json().get("detail", "Invalid username or password.")
                            st.error(f"Login Failed: {err_detail}")
                    except Exception as e:
                        st.error(f"Connection Error: Could not reach the backend. Details: {str(e)}")
                        
    # SIGN UP TAB
    with tab2:
        st.subheader("Register Account")
        signup_username = st.text_input("Choose Username", key="signup_username_input")
        signup_email = st.text_input("Email Address (Optional)", key="signup_email_input")
        signup_password = st.text_input("Password (min 6 characters)", type="password", key="signup_password_input")
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Register & Login", key="signup_submit_btn", use_container_width=True):
            if not signup_username or not signup_password:
                st.error("Username and password are required fields.")
            elif len(signup_password) < 6:
                st.error("Password must be at least 6 characters in length.")
            else:
                with st.spinner("Creating profile..."):
                    try:
                        # Send JSON data for registration
                        user_in = {
                            "username": signup_username,
                            "password": signup_password
                        }
                        if signup_email:
                            user_in["email"] = signup_email
                            
                        response = requests.post(f"{API_URL}/auth/signup", json=user_in)
                        
                        if response.status_code == 201:
                            # Auto login after successful signup
                            login_payload = {"username": signup_username, "password": signup_password}
                            login_res = requests.post(f"{API_URL}/auth/token", data=login_payload)
                            
                            if login_res.status_code == 200:
                                res_data = login_res.json()
                                st.session_state["token"] = res_data["access_token"]
                                st.session_state["username"] = signup_username
                                st.session_state["current_page"] = "dashboard"
                                st.success("Account registered successfully! Redirecting...")
                                st.rerun()
                        else:
                            err_detail = response.json().get("detail", "Registration failed.")
                            st.error(f"Signup Failed: {err_detail}")
                    except Exception as e:
                        st.error(f"Connection Error: Could not reach the backend. Details: {str(e)}")
                        
    # Demo credentials notice
    st.markdown("""
    <div style="margin-top: 20px; font-size: 11px; text-align: center; color: #A29BFE;">
        💡 Quick Demo: Use Username <b>demo_user</b> and Password <b>password123</b>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
