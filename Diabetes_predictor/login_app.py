import streamlit as st

# Demo users  {username: (password, is_admin)}
USERS = {
    "admin":   ("admin123",  True),
    "doctor":  ("doc123",    False),
    "patient": ("pass123",   False),
}


def run():
    # ── Centred login card ─────────────────────────────────────────────────────
    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        st.markdown("""
        <div style='text-align:center; padding: 40px 0 20px'>
            <div style='font-size:3rem'>🏥</div>
            <h1 style='font-family:Sora,sans-serif; font-size:2rem; font-weight:800;
                       color:#23239C; margin:8px 0 4px'>HealthGuard Pro</h1>
            <p style='color:#666; font-size:.95rem'>
                AI-Powered Diabetes Risk Assessment Platform
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="hg-card">', unsafe_allow_html=True)
        st.markdown("### Sign in to your account")

        username = st.text_input("Username", placeholder="Enter your username", key="login_user")
        password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_pass")

        col1, col2 = st.columns(2)
        login_clicked = col1.button("Login", use_container_width=True)
        forgot_clicked = col2.button("Forgot Password?", use_container_width=True)

        st.markdown("---")
        _, reg_col, _ = st.columns([1, 2, 1])
        register_clicked = reg_col.button("Don't have an account? Register here", use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # ── Demo credentials hint ──────────────────────────────────────────────
        st.markdown("""
        <div class="alert-info" style='margin-top:14px; font-size:.85rem'>
            <b>Demo credentials</b><br>
            Admin: <code>admin</code> / <code>admin123</code><br>
            Patient: <code>patient</code> / <code>pass123</code>
        </div>
        """, unsafe_allow_html=True)

        # ── Handlers ──────────────────────────────────────────────────────────
        if login_clicked:
            _handle_login(username, password)

        if forgot_clicked:
            _show_forgot()

        if register_clicked:
            _show_register()


def _handle_login(username: str, password: str):
    if not username or not password:
        st.error("Please enter both username and password.")
        return
    entry = USERS.get(username.strip().lower())
    if entry and entry[0] == password:
        st.session_state.logged_in = True
        st.session_state.username = username.strip()
        st.session_state.is_admin = entry[1]
        st.success(f"Welcome, {username}! Redirecting…")
        st.rerun()
    else:
        st.error("Invalid username or password. Please try again.")


@st.dialog("Forgot Password")
def _show_forgot():
    st.markdown("Enter your registered email address and we'll send a reset link.")
    email = st.text_input("Email Address", placeholder="brayoombati046@gmail.com")
    if st.button("Send Reset Link"):
        if email and "@" in email:
            st.success(f"Password reset link sent to **{email}** (demo only).") #i will connect apps password
        else:
            st.error("Please enter a valid email address.")


@st.dialog("Create Account")
def _show_register():
    st.markdown("### Create a new account")
    name   = st.text_input("Full Name")
    email  = st.text_input("Email Address")
    pwd    = st.text_input("Password", type="password")
    cpwd   = st.text_input("Confirm Password", type="password")
    if st.button("Register"):
        if not all([name, email, pwd, cpwd]):
            st.error("All fields are required.")
        elif pwd != cpwd:
            st.error("Passwords do not match.")
        elif "@" not in email:
            st.error("Invalid email address.")
        else:
            st.success("Account created! Please login with your credentials (demo — not persisted).")
