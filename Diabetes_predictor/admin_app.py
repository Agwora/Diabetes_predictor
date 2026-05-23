"""
admin_app.py – Admin-facing application
Mirrors the tkinter AdminPage:
  Dashboard | Patient Records | Risk Analytics |
  Notifications | System Reports | User Management | System Settings
"""
from __future__ import annotations
import random
import streamlit as st
from datetime import datetime, timedelta
import pandas as pd


# ── Navigation items ───────────────────────────────────────────────────────────
NAV_ITEMS = [
    ("📊", "Dashboard",        "dashboard"),
    ("👥", "Patient Records",  "patients"),
    ("📈", "Risk Analytics",   "analytics"),
    ("🔔", "Notifications",    "notifications"),
    ("📋", "System Reports",   "reports"),
    ("🔐", "User Management",  "users"),
    ("⚙️",  "System Settings", "settings"),
]


def _sidebar():
    with st.sidebar:
        st.markdown("""
        <div style='padding:18px 0 10px; text-align:center'>
            <div style='font-size:2rem'>🛡️</div>
            <div style='font-family:Sora,sans-serif; font-size:1.1rem; font-weight:700; margin:4px 0'>
                Admin Panel
            </div>
            <div style='font-size:.8rem; opacity:.8'>HealthGuard Pro</div>
        </div>
        <hr style='border:1px solid rgba(255,255,255,.2); margin:0 0 12px'>
        """, unsafe_allow_html=True)

        for icon, label, page_key in NAV_ITEMS:
            if st.button(f"{icon}  {label}", key=f"admin_nav_{page_key}",
                         use_container_width=True):
                st.session_state.page = page_key
                st.rerun()

        st.markdown("<hr style='border:1px solid rgba(255,255,255,.2); margin:12px 0'>",
                    unsafe_allow_html=True)
        if st.button("🚪  Logout", use_container_width=True):
            for k in ["logged_in", "username", "is_admin", "page"]:
                st.session_state.pop(k, None)
            st.rerun()


def run():
    _sidebar()

    page = st.session_state.get("page", "dashboard")
    if   page == "dashboard":     _page_dashboard()
    elif page == "patients":      _page_patients()
    elif page == "analytics":     _page_analytics()
    elif page == "notifications": _page_notifications()
    elif page == "reports":       _page_reports()
    elif page == "users":         _page_users()
    elif page == "settings":      _page_settings()
    else:                         _page_dashboard()


# ══════════════════════════════════════════════════════════════════════════════
#  ADMIN DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
def _page_dashboard():
    st.markdown('<p class="section-title">Admin Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">System-wide overview and key performance indicators</p>',
                unsafe_allow_html=True)

    # ── Stat cards ─────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    _stat_card(c1, "👥 Total Patients",    "1,247", "#23239C", "↑ 12% from last month", "metric-blue")
    _stat_card(c2, "⚠️ High Risk Cases",   "156",   "#FF6B6B", "↑ 8% from last month",  "metric-red")
    _stat_card(c3, "📋 Assessments Today", "47",    "#4ECDC4", "↔ Same as yesterday",   "metric-teal")
    _stat_card(c4, "✅ System Uptime",     "99.8%", "#96CEB4", "No issues reported",    "metric-green")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Activity + Alerts ──────────────────────────────────────────────────────
    col_l, col_r = st.columns(2)

    with col_l:
        st.markdown('<div class="hg-card metric-blue">', unsafe_allow_html=True)
        st.markdown("**🕒 Recent Activity**")
        activities = [
            ("👤", "New patient registration – John Doe",        "2 min ago"),
            ("⚠️", "High risk assessment – Sarah Smith",         "15 min ago"),
            ("💾", "System backup completed",                    "1 hr ago"),
            ("🤖", "Model retraining initiated",                 "3 hrs ago"),
            ("🔐", "New admin user created",                     "Yesterday"),
        ]
        for icon, text, time_ in activities:
            st.markdown(f"""
            <div style='display:flex; justify-content:space-between; padding:8px 0;
                        border-bottom:1px solid #f0f0f0; font-size:.88rem'>
                <span>{icon} {text}</span>
                <span style='color:#aaa; white-space:nowrap; margin-left:10px'>{time_}</span>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_r:
        st.markdown('<div class="hg-card metric-red">', unsafe_allow_html=True)
        st.markdown("**🚨 System Alerts**")
        alerts = [
            ("3 high-risk cases need immediate review",   "alert-danger"),
            ("Database backup is overdue by 2 days",      "alert-warn"),
            ("Model accuracy dropped by 2% this week",    "alert-warn"),
            ("Disk usage at 78% – consider cleanup",      "alert-info"),
        ]
        for msg, css in alerts:
            st.markdown(f'<div class="{css}">⚠️ {msg}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Trend chart ────────────────────────────────────────────────────────────
    st.markdown('<div class="hg-card">', unsafe_allow_html=True)
    st.markdown("**📈 Daily Assessments – Last 14 Days**")
    dates  = [(datetime.today() - timedelta(days=i)).strftime("%b %d") for i in range(13, -1, -1)]
    counts = [random.randint(30, 70) for _ in dates]
    df = pd.DataFrame({"Date": dates, "Assessments": counts})
    st.bar_chart(df.set_index("Date"), height=220, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)


def _stat_card(col, title, value, color, trend, css_cls):
    with col:
        st.markdown(f"""
        <div class="hg-card {css_cls}" style='text-align:center; padding:22px 16px'>
            <div style='color:#888; font-size:.78rem; font-weight:600;
                        text-transform:uppercase; letter-spacing:.06em; margin-bottom:8px'>{title}</div>
            <div style='font-family:Sora,sans-serif; font-size:2rem; font-weight:800;
                        color:{color}; line-height:1'>{value}</div>
            <div style='color:#999; font-size:.78rem; margin-top:8px'>{trend}</div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PATIENT RECORDS
# ══════════════════════════════════════════════════════════════════════════════
SAMPLE_PATIENTS = [
    {"ID": "P001", "Name": "John Doe",      "Age": 45, "Gender": "Male",
     "Risk Score": 72, "Last Assessment": "2024-01-15", "Status": "High Risk"},
    {"ID": "P002", "Name": "Jane Smith",    "Age": 38, "Gender": "Female",
     "Risk Score": 35, "Last Assessment": "2024-01-14", "Status": "Moderate"},
    {"ID": "P003", "Name": "Mike Johnson",  "Age": 29, "Gender": "Male",
     "Risk Score": 15, "Last Assessment": "2024-01-13", "Status": "Low Risk"},
    {"ID": "P004", "Name": "Sarah Wilson",  "Age": 52, "Gender": "Female",
     "Risk Score": 84, "Last Assessment": "2024-01-12", "Status": "Critical"},
    {"ID": "P005", "Name": "David Brown",   "Age": 61, "Gender": "Male",
     "Risk Score": 67, "Last Assessment": "2024-01-11", "Status": "High Risk"},
    {"ID": "P006", "Name": "Emily Davis",   "Age": 33, "Gender": "Female",
     "Risk Score": 22, "Last Assessment": "2024-01-10", "Status": "Moderate"},
    {"ID": "P007", "Name": "Chris Martin",  "Age": 47, "Gender": "Male",
     "Risk Score": 58, "Last Assessment": "2024-01-09", "Status": "High Risk"},
    {"ID": "P008", "Name": "Anna White",    "Age": 41, "Gender": "Female",
     "Risk Score": 9,  "Last Assessment": "2024-01-08", "Status": "Low Risk"},
]


def _page_patients():
    st.markdown('<p class="section-title">Patient Record Management</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Search, filter, and manage all patient records</p>',
                unsafe_allow_html=True)

    # ── Search & filter ────────────────────────────────────────────────────────
    c1, c2, c3 = st.columns([2, 1, 1])
    search  = c1.text_input("🔍 Search patients", placeholder="Name or Patient ID…")
    filter_ = c2.selectbox("Filter", ["All Patients", "High Risk", "Critical", "Moderate", "Low Risk"])
    _      = c3.button("🔄 Refresh", use_container_width=True)

    # Apply filters
    patients = SAMPLE_PATIENTS[:]
    if search:
        q = search.lower()
        patients = [p for p in patients if q in p["Name"].lower() or q in p["ID"].lower()]
    if filter_ != "All Patients":
        patients = [p for p in patients if p["Status"] == filter_]

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Summary strip ──────────────────────────────────────────────────────────
    cc = st.columns(4)
    cc[0].metric("Showing",    len(patients))
    cc[1].metric("Critical",   sum(1 for p in patients if p["Status"] == "Critical"))
    cc[2].metric("High Risk",  sum(1 for p in patients if p["Status"] == "High Risk"))
    cc[3].metric("Avg Risk",   f"{sum(p['Risk Score'] for p in patients)//max(len(patients),1)}%")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Table header ───────────────────────────────────────────────────────────
    st.markdown("""
    <div style='display:grid; grid-template-columns:70px 160px 60px 70px 110px 140px 110px 120px;
                gap:8px; background:#eef0ff; padding:10px 16px; border-radius:10px 10px 0 0;
                font-weight:700; font-size:.8rem; color:#23239C; text-transform:uppercase;
                letter-spacing:.05em'>
        <span>ID</span><span>Name</span><span>Age</span><span>Gender</span>
        <span>Risk Score</span><span>Last Assessment</span><span>Status</span><span>Actions</span>
    </div>
    """, unsafe_allow_html=True)

    status_colors = {
        "Low Risk":  ("#096", "#e6ffee"),
        "Moderate":  ("#b36200", "#fff3e0"),
        "High Risk": ("#c00", "#ffe0e0"),
        "Critical":  ("#fff", "#c00"),
    }
    risk_bar_color = lambda s: "#96CEB4" if s < 20 else "#FFC145" if s < 50 else "#FF6B6B" if s < 75 else "#C53030"

    for i, p in enumerate(patients):
        bg  = "#ffffff" if i % 2 == 0 else "#f9faff"
        sc, bc = status_colors.get(p["Status"], ("#333", "#eee"))
        rb = risk_bar_color(p["Risk Score"])

        st.markdown(f"""
        <div style='display:grid; grid-template-columns:70px 160px 60px 70px 110px 140px 110px 120px;
                    gap:8px; background:{bg}; padding:10px 16px; border-bottom:1px solid #eee;
                    align-items:center; font-size:.88rem'>
            <span style='font-weight:700; color:#23239C'>{p["ID"]}</span>
            <span style='font-weight:600'>{p["Name"]}</span>
            <span>{p["Age"]}</span>
            <span>{p["Gender"]}</span>
            <span style='font-weight:700; color:{rb}'>{p["Risk Score"]}%</span>
            <span style='color:#666'>{p["Last Assessment"]}</span>
            <span style='background:{bc}; color:{sc}; padding:3px 10px; border-radius:20px;
                         font-weight:600; font-size:.78rem'>{p["Status"]}</span>
            <span style='color:#23239C; font-weight:600; cursor:pointer'>View · Edit</span>
        </div>
        """, unsafe_allow_html=True)

    # ── Add patient button ─────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("➕ Add New Patient", type="primary"):
        _add_patient_dialog()


@st.dialog("Add New Patient", width="large")
def _add_patient_dialog():
    c1, c2 = st.columns(2)
    name   = c1.text_input("Full Name")
    age    = c2.number_input("Age", 1, 120, 35)
    gender = c1.selectbox("Gender", ["Male", "Female", "Other"])
    email  = c2.text_input("Email")
    notes  = st.text_area("Clinical Notes", height=80)
    if st.button("Save Patient", type="primary"):
        if name:
            st.success(f"Patient **{name}** added successfully (demo – not persisted).")
        else:
            st.error("Patient name is required.")


# ══════════════════════════════════════════════════════════════════════════════
#  RISK ANALYTICS
# ══════════════════════════════════════════════════════════════════════════════
def _page_analytics():
    st.markdown('<p class="section-title">Risk Analytics</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Population-level risk trends and distribution analysis</p>',
                unsafe_allow_html=True)

    # ── Distribution cards ─────────────────────────────────────────────────────
    st.markdown("#### Risk Distribution")
    c1, c2, c3, c4 = st.columns(4)
    dist = [
        (c1, "Low Risk (0–20%)",       "45%",  562, "#96CEB4", "metric-green"),
        (c2, "Moderate (21–50%)",      "30%",  375, "#FFC145", "metric-amber"),
        (c3, "High Risk (51–75%)",     "18%",  225, "#FF6B6B", "metric-red"),
        (c4, "Critical (76–100%)",     "7%",    87, "#C53030", "metric-red"),
    ]
    for col, label, pct, count, color, cls in dist:
        with col:
            st.markdown(f"""
            <div class="hg-card {cls}" style='text-align:center; padding:20px 12px'>
                <div style='font-size:.78rem; font-weight:600; color:#888;
                            text-transform:uppercase; letter-spacing:.06em'>{label}</div>
                <div style='font-family:Sora,sans-serif; font-size:2rem; font-weight:800;
                            color:{color}; margin:8px 0'>{pct}</div>
                <div style='color:#999; font-size:.8rem'>{count} patients</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts row ─────────────────────────────────────────────────────────────
    cl, cr = st.columns(2)

    with cl:
        st.markdown('<div class="hg-card">', unsafe_allow_html=True)
        st.markdown("**📊 Risk Distribution by Age Group**")
        age_groups = ["18–30", "31–45", "46–60", "61–75", "75+"]
        avg_risk   = [18, 32, 52, 67, 74]
        df1 = pd.DataFrame({"Age Group": age_groups, "Avg Risk Score": avg_risk})
        st.bar_chart(df1.set_index("Age Group"), height=250, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with cr:
        st.markdown('<div class="hg-card">', unsafe_allow_html=True)
        st.markdown("**📈 Monthly High-Risk Cases Trend**")
        months     = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan"]
        high_risk  = [110, 118, 125, 130, 138, 149, 156]
        df2 = pd.DataFrame({"Month": months, "High-Risk Cases": high_risk})
        st.line_chart(df2.set_index("Month"), height=250, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Top risk factors table ─────────────────────────────────────────────────
    st.markdown('<div class="hg-card">', unsafe_allow_html=True)
    st.markdown("**🔬 Top Contributing Risk Factors**")
    factors_df = pd.DataFrame({
        "Risk Factor":      ["Family History", "High BMI", "Sedentary Lifestyle",
                             "High Glucose", "Poor Diet", "Smoking"],
        "Prevalence (%)":   [38, 46, 52, 29, 61, 22],
        "Avg Risk Impact":  ["+15 pts", "+12 pts", "+10 pts", "+9 pts", "+8 pts", "+6 pts"],
        "Patients Affected":[474, 574, 649, 362, 761, 274],
    })
    st.dataframe(factors_df, use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  NOTIFICATIONS
# ══════════════════════════════════════════════════════════════════════════════
def _page_notifications():
    st.markdown('<p class="section-title">Notification Centre</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Manage and broadcast system notifications</p>',
                unsafe_allow_html=True)

    # ── Broadcast form ─────────────────────────────────────────────────────────
    with st.expander("📢 Send Broadcast Notification", expanded=False):
        with st.form("broadcast_form"):
            c1, c2 = st.columns(2)
            b_title    = c1.text_input("Notification Title")
            b_audience = c2.selectbox("Audience", ["All Users", "Patients Only", "Admins Only"])
            b_message  = st.text_area("Message", height=80)
            b_type     = st.selectbox("Type", ["Info", "Warning", "Success", "Error"])
            if st.form_submit_button("Send Broadcast", type="primary"):
                if b_title and b_message:
                    st.success(f"Broadcast sent to **{b_audience}**: '{b_title}'")
                else:
                    st.error("Title and message are required.")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Existing notifications ─────────────────────────────────────────────────
    col_h, col_clear = st.columns([4, 1])
    col_h.markdown("#### System Notifications")
    if col_clear.button("🗑️ Clear All"):
        st.info("All notifications cleared (demo).")

    notifications = [
        ("System",   "Database maintenance scheduled for tonight at 2 AM",
         "2 hours ago",  "info",   False),
        ("Alert",    "3 high-risk cases detected and need immediate review",
         "1 day ago",   "danger", False),
        ("Update",   "AI Model v2.1 deployed successfully with 91.4% accuracy",
         "2 days ago",  "ok",     True),
        ("Security", "New login detected from unknown device",
         "3 days ago",  "danger", True),
        ("Report",   "Monthly system report is now available for download",
         "4 days ago",  "info",   True),
    ]

    css_map = {"info": "alert-info", "danger": "alert-danger",
               "ok": "alert-ok", "warn": "alert-warn"}

    for source, message, time_, kind, read in notifications:
        dot = "🔵" if not read else "⚪"
        css = css_map.get(kind, "alert-info")
        st.markdown(f"""
        <div class="{css}" style='border-radius:10px; margin:8px 0; padding:14px 18px'>
            <div style='display:flex; justify-content:space-between; align-items:center'>
                <span style='font-weight:700'>{dot} [{source}]</span>
                <span style='font-size:.78rem; color:#888'>{time_}</span>
            </div>
            <div style='font-size:.9rem; margin-top:4px'>{message}</div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  SYSTEM REPORTS
# ══════════════════════════════════════════════════════════════════════════════
def _page_reports():
    st.markdown('<p class="section-title">System Reports</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Generate and export comprehensive system reports</p>',
                unsafe_allow_html=True)

    report_types = [
        ("📅", "Daily Activity Report",
         "View today's system usage, login events, and assessment activity.",
         ["PDF", "CSV", "Excel"]),
        ("⚠️", "Risk Assessment Summary",
         "Comprehensive risk analysis across all patients with trend data.",
         ["PDF", "CSV"]),
        ("🔐", "User Activity Log",
         "Detailed log of all user logins, actions, and data access events.",
         ["CSV", "Excel"]),
        ("⚡", "System Performance",
         "Server uptime, response times, API latency, and bottleneck analysis.",
         ["PDF"]),
        ("🤖", "Model Accuracy Report",
         "AI model performance, confusion matrix, accuracy trends, and drift analysis.",
         ["PDF", "CSV"]),
        ("📊", "Population Health Summary",
         "Aggregate health trends, risk factor prevalence, and intervention outcomes.",
         ["PDF", "CSV", "Excel"]),
    ]

    for icon, title, desc, formats in report_types:
        st.markdown('<div class="hg-card metric-blue" style="margin-bottom:12px">',
                    unsafe_allow_html=True)
        c1, c2 = st.columns([3, 1])
        with c1:
            st.markdown(f"""
            <div style='display:flex; gap:14px; align-items:flex-start'>
                <span style='font-size:1.8rem'>{icon}</span>
                <div>
                    <div style='font-family:Sora,sans-serif; font-weight:700; font-size:1rem;
                                color:#23239C'>{title}</div>
                    <div style='color:#555; font-size:.86rem; margin-top:3px'>{desc}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            fmt = st.selectbox("Format", formats, key=f"fmt_{title}", label_visibility="collapsed")
            if st.button(f"Generate {fmt}", key=f"gen_{title}", use_container_width=True):
                st.toast(f"✅ {title} ({fmt}) generated!", icon="📄")
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Quick stats ────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="hg-card">', unsafe_allow_html=True)
    st.markdown("**📈 Report Generation Activity – Last 30 Days**")
    days   = [(datetime.today() - timedelta(days=i)).strftime("%b %d") for i in range(29, -1, -1)]
    counts = [random.randint(1, 12) for _ in days]
    df = pd.DataFrame({"Date": days, "Reports Generated": counts})
    st.bar_chart(df.set_index("Date"), height=180, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  USER MANAGEMENT
# ══════════════════════════════════════════════════════════════════════════════
SAMPLE_USERS = [
    {"Email": "admin@healthguard.com",      "Role": "Administrator", "Status": "Active",
     "Created": "2024-01-01", "Last Login": "Today"},
    {"Email": "doctor.smith@hospital.com",  "Role": "Doctor",        "Status": "Active",
     "Created": "2024-01-10", "Last Login": "Yesterday"},
    {"Email": "nurse.jones@hospital.com",   "Role": "Nurse",         "Status": "Inactive",
     "Created": "2024-01-05", "Last Login": "2024-01-20"},
    {"Email": "patient.doe@email.com",      "Role": "Patient",       "Status": "Active",
     "Created": "2024-01-15", "Last Login": "2 days ago"},
    {"Email": "analyst.kim@healthguard.com","Role": "Analyst",       "Status": "Active",
     "Created": "2024-01-20", "Last Login": "3 days ago"},
]


def _page_users():
    st.markdown('<p class="section-title">User Management</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Manage all system users, roles, and permissions</p>',
                unsafe_allow_html=True)

    # ── Summary ────────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Users",   len(SAMPLE_USERS))
    c2.metric("Active",        sum(1 for u in SAMPLE_USERS if u["Status"] == "Active"))
    c3.metric("Inactive",      sum(1 for u in SAMPLE_USERS if u["Status"] == "Inactive"))
    c4.metric("Administrators",sum(1 for u in SAMPLE_USERS if u["Role"] == "Administrator"))

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Add user button ────────────────────────────────────────────────────────
    _, btn_col = st.columns([4, 1])
    if btn_col.button("➕ Add New User", type="primary", use_container_width=True):
        _add_user_dialog()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── User table ─────────────────────────────────────────────────────────────
    for u in SAMPLE_USERS:
        active = u["Status"] == "Active"
        sc = "#4ECDC4" if active else "#FF6B6B"
        bg = "#f9faff"

        st.markdown(f"""
        <div class="hg-card" style='padding:16px 20px; margin-bottom:8px;
             display:grid; grid-template-columns:1fr 120px 100px 140px 150px 130px;
             gap:12px; align-items:center; font-size:.88rem'>
            <div>
                <div style='font-weight:700; color:#23239C'>{u["Email"]}</div>
                <div style='color:#888; font-size:.78rem'>Created: {u["Created"]}</div>
            </div>
            <span style='font-weight:600'>{u["Role"]}</span>
            <span style='color:{sc}; font-weight:700'>{u["Status"]}</span>
            <span style='color:#666'>Last: {u["Last Login"]}</span>
            <span style='color:#23239C; font-weight:600; cursor:pointer'>✏️ Edit</span>
            <span style='color:#FF6B6B; font-weight:600; cursor:pointer'>🗑️ Delete</span>
        </div>
        """, unsafe_allow_html=True)


@st.dialog("Add New User", width="large")
def _add_user_dialog():
    c1, c2 = st.columns(2)
    email   = c1.text_input("Email Address")
    role    = c2.selectbox("Role", ["Patient", "Nurse", "Doctor", "Analyst", "Administrator"])
    pwd     = c1.text_input("Password", type="password")
    cpwd    = c2.text_input("Confirm Password", type="password")
    status  = st.selectbox("Status", ["Active", "Inactive"])
    if st.button("Create User", type="primary"):
        if not email or not pwd:
            st.error("Email and password are required.")
        elif pwd != cpwd:
            st.error("Passwords do not match.")
        else:
            st.success(f"User **{email}** created with role **{role}** (demo – not persisted).")


# ══════════════════════════════════════════════════════════════════════════════
#  SYSTEM SETTINGS
# ══════════════════════════════════════════════════════════════════════════════
def _page_settings():
    st.markdown('<p class="section-title">System Settings</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Configure AI model, thresholds, and system behaviour</p>',
                unsafe_allow_html=True)

    # ── AI Model config ────────────────────────────────────────────────────────
    st.markdown('<div class="hg-card metric-blue">', unsafe_allow_html=True)
    st.markdown("#### 🤖 AI Model Configuration")
    c1, c2, c3 = st.columns(3)
    c1.metric("Model Version",     "v2.1.0")
    c2.metric("Current Accuracy",  "91.4%")
    c3.metric("Last Trained",      "Jan 14, 2024")

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    acc_threshold   = c1.slider("Accuracy Threshold (%)", 70, 99, 85)
    retrain_freq    = c2.selectbox("Retraining Frequency", ["Daily", "Weekly", "Monthly", "Manual"])

    c1, c2, c3 = st.columns(3)
    if c1.button("🔄 Retrain Model Now", type="primary"):
        st.toast("Model retraining initiated!", icon="🤖")
    if c2.button("📊 View Model Report"):
        st.toast("Opening model accuracy report…", icon="📊")
    if c3.button("💾 Backup Configuration"):
        st.toast("Configuration backed up!", icon="💾")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Risk thresholds ────────────────────────────────────────────────────────
    st.markdown('<div class="hg-card metric-amber">', unsafe_allow_html=True)
    st.markdown("#### ⚠️ Risk Category Thresholds")
    c1, c2, c3 = st.columns(3)
    low_max  = c1.slider("Low Risk  upper bound (%)",      1,  100, 20)
    mod_max  = c2.slider("Moderate Risk upper bound (%)",  1,  100, 50)
    high_max = c3.slider("High Risk upper bound (%)",      1,  100, 75)
    st.caption(f"Critical Risk: {high_max}–100%")

    if st.button("💾 Save Thresholds", type="primary"):
        st.success("Risk thresholds updated successfully.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Notification settings ──────────────────────────────────────────────────
    st.markdown('<div class="hg-card">', unsafe_allow_html=True)
    st.markdown("#### 🔔 Notification Settings")
    c1, c2 = st.columns(2)
    c1.toggle("Email Alerts for High-Risk Cases", value=True)
    c2.toggle("Daily Summary Report Email",        value=True)
    c1.toggle("SMS Alerts for Critical Cases",     value=False)
    c2.toggle("Slack Integration",                  value=False)

    alert_email = st.text_input("Alert Email Address", value="alerts@healthguardpro.com")
    if st.button("💾 Save Notification Settings", type="primary"):
        st.success("Notification settings saved.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Database settings ──────────────────────────────────────────────────────
    st.markdown('<div class="hg-card metric-teal">', unsafe_allow_html=True)
    st.markdown("#### 🗄️ Database & Backup")
    c1, c2, c3 = st.columns(3)
    c1.metric("DB Size",          "2.4 GB")
    c2.metric("Last Backup",      "Jan 13, 2024")
    c3.metric("Backup Frequency", "Daily")

    c1, c2, c3 = st.columns(3)
    if c1.button("💾 Run Manual Backup"):
        st.toast("Database backup started!", icon="💾")
    if c2.button("🗜️ Optimise Database"):
        st.toast("Database optimisation running…", icon="🗜️")
    if c3.button("📥 Export Full Database"):
        st.toast("Database export prepared for download.", icon="📥")
    st.markdown("</div>", unsafe_allow_html=True)
