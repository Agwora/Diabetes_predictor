import streamlit as st

# ── Page config must be FIRST Streamlit call ──────────────────────────────────
st.set_page_config(
    page_title="HealthGuard Pro",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Shared CSS injected once ───────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;700&family=Sora:wght@400;600;700;800&display=swap');

/* ── Global reset ── */
*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background: #f0f4ff;
    color: #1a1a2e;
}
.stApp { background: linear-gradient(135deg, #f0f4ff 0%, #e8edff 50%, #dce8ff 100%); }

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="collapsedControl"] { display: none; }

/* ── Cards ── */
.hg-card {
    background: #ffffff;
    border-radius: 16px;
    padding: 28px;
    box-shadow: 0 2px 20px rgba(35,35,156,.08);
    border: 1.5px solid rgba(35,35,156,.1);
    transition: box-shadow .2s;
}
.hg-card:hover { box-shadow: 0 6px 30px rgba(35,35,156,.14); }

/* ── Metric card colours ── */
.metric-blue  { border-top: 4px solid #23239C; }
.metric-red   { border-top: 4px solid #FF6B6B; }
.metric-teal  { border-top: 4px solid #4ECDC4; }
.metric-green { border-top: 4px solid #96CEB4; }
.metric-amber { border-top: 4px solid #FFC145; }

/* ── Primary button ── */
.stButton > button {
    background: #23239C !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    padding: .55rem 1.4rem !important;
    transition: background .2s !important;
}
.stButton > button:hover { background: #3838b0 !important; }

/* ── Inputs ── */
.stTextInput input, .stSelectbox select, .stNumberInput input {
    border-radius: 8px !important;
    border: 1.5px solid #c5c8e8 !important;
}
.stTextInput input:focus { border-color: #23239C !important; box-shadow: 0 0 0 2px rgba(35,35,156,.15) !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] { background: #eef0ff; border-radius: 12px; padding: 4px; gap: 4px; }
.stTabs [data-baseweb="tab"] { border-radius: 8px; font-weight: 600; color: #23239C; }
.stTabs [aria-selected="true"] { background: #23239C !important; color: #fff !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #23239C !important;
    border-right: none !important;
}
[data-testid="stSidebar"] * { color: #fff !important; }
[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,.15) !important;
    border: 1px solid rgba(255,255,255,.3) !important;
    width: 100% !important;
    text-align: left !important;
}
[data-testid="stSidebar"] .stButton > button:hover { background: rgba(255,255,255,.25) !important; }

/* ── Nav pill buttons ── */
.nav-btn {
    display: flex; align-items: center; gap: 10px;
    padding: 12px 16px; border-radius: 10px;
    font-weight: 600; cursor: pointer; font-size: .95rem;
    transition: background .15s;
    color: #fff;
    margin: 2px 0;
}
.nav-btn:hover { background: rgba(255,255,255,.2); }
.nav-btn.active { background: rgba(255,255,255,.25); border-left: 3px solid #fff; }

/* ── Risk badge colours ── */
.badge-low    { color: #096; background:#e6ffee; padding:3px 10px; border-radius:20px; font-weight:600; }
.badge-mod    { color: #b36200; background:#fff3e0; padding:3px 10px; border-radius:20px; font-weight:600; }
.badge-high   { color: #c00; background:#ffe0e0; padding:3px 10px; border-radius:20px; font-weight:600; }
.badge-crit   { color: #fff; background:#c00; padding:3px 10px; border-radius:20px; font-weight:600; }

/* ── Section header ── */
.section-title {
    font-family: 'Sora', sans-serif;
    font-size: 1.6rem; font-weight: 800;
    color: #23239C; margin-bottom: 4px;
}
.section-sub { color: #666; font-size: .9rem; margin-bottom: 20px; }

/* ── Alert boxes ── */
.alert-warn { background:#fff8e1; border-left:4px solid #FFC145; padding:12px 16px; border-radius:8px; margin:6px 0; }
.alert-danger { background:#fff0f0; border-left:4px solid #FF6B6B; padding:12px 16px; border-radius:8px; margin:6px 0; }
.alert-info  { background:#e8f4ff; border-left:4px solid #45B7D1; padding:12px 16px; border-radius:8px; margin:6px 0; }
.alert-ok    { background:#e8fff5; border-left:4px solid #4ECDC4; padding:12px 16px; border-radius:8px; margin:6px 0; }

/* ── Result score big number ── */
.big-score { font-family:'Sora',sans-serif; font-size:3rem; font-weight:800; }
</style>
""", unsafe_allow_html=True)

# ── Session state defaults ─────────────────────────────────────────────────────
def init_session():
    defaults = {
        "logged_in": False,
        "username": "",
        "is_admin": False,
        "page": "dashboard",
        "assessment_history": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()

# ── Route to correct app ───────────────────────────────────────────────────────
if st.session_state.logged_in:
    if st.session_state.is_admin:
        import admin_app
        admin_app.run()
    else:
        import home_app
        home_app.run()
else:
    import login_app
    login_app.run()
