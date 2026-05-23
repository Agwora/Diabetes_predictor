"""
home_app.py – Patient-facing application
Mirrors the tkinter HomePage:  Dashboard | Assessment | History
"""
from __future__ import annotations
import random
import streamlit as st
from datetime import datetime


# ── Sidebar navigation ─────────────────────────────────────────────────────────
NAV_ITEMS = [
    ("🏠", "Home",         "dashboard"),
    ("📋", "Assessment",   "assessment"),
    ("📈", "History",      "history"),
    ("ℹ️",  "About",        "about"),
    ("⚙️",  "Services",    "services"),
    ("📞", "Contact",      "contact"),
]


def _sidebar():
    with st.sidebar:
        st.markdown(f"""
        <div style='padding:18px 0 10px; text-align:center'>
            <div style='font-size:2rem'>🏥</div>
            <div style='font-family:Sora,sans-serif; font-size:1.1rem; font-weight:700; margin:4px 0'>
                HealthGuard Pro
            </div>
            <div style='font-size:.8rem; opacity:.8'>
                Welcome, {st.session_state.username} 👋
            </div>
        </div>
        <hr style='border:1px solid rgba(255,255,255,.2); margin:0 0 12px'>
        """, unsafe_allow_html=True)

        for icon, label, page_key in NAV_ITEMS:
            active = st.session_state.page == page_key
            style = "background:rgba(255,255,255,.25); border-left:3px solid #fff;" if active else ""
            if st.button(f"{icon}  {label}", key=f"nav_{page_key}",
                         use_container_width=True):
                st.session_state.page = page_key
                st.rerun()

        st.markdown("<hr style='border:1px solid rgba(255,255,255,.2); margin:12px 0'>",
                    unsafe_allow_html=True)

        # Notifications
        if st.button("🔔  Notifications", use_container_width=True):
            st.session_state.show_notifications = True

        # Logout
        if st.button("🚪  Logout", use_container_width=True):
            for k in ["logged_in", "username", "is_admin", "page", "assessment_history"]:
                st.session_state.pop(k, None)
            st.rerun()


# ── Public entry point ─────────────────────────────────────────────────────────
def run():
    if "show_notifications" not in st.session_state:
        st.session_state.show_notifications = False

    _sidebar()

    page = st.session_state.page
    if page == "dashboard":   _page_dashboard()
    elif page == "assessment": _page_assessment()
    elif page == "history":    _page_history()
    elif page == "about":      _page_about()
    elif page == "services":   _page_services()
    elif page == "contact":    _page_contact()
    else:                      _page_dashboard()

    if st.session_state.show_notifications:
        _show_notifications_dialog()


# ══════════════════════════════════════════════════════════════════════════════
#  DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
def _page_dashboard():
    st.markdown('<p class="section-title">Health Dashboard</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Your personalised health overview</p>', unsafe_allow_html=True)

    # ── Key metric cards ───────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    _metric_card(c1, "⚠️ Risk Score",      "72%",           "Moderate Risk",  "#FF6B6B", "metric-red")
    _metric_card(c2, "💚 Health Score",    "84%",           "Good Health",    "#4ECDC4", "metric-teal")
    _metric_card(c3, "📅 Next Checkup",    "Dec 15, 2024",  "In 30 days",     "#45B7D1", "metric-blue")
    _metric_card(c4, "❤️ Vital Signs",     "Normal",        "All stable",     "#96CEB4", "metric-green")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Two chart panels ───────────────────────────────────────────────────────
    l, r = st.columns(2)

    with l:
        st.markdown('<div class="hg-card">', unsafe_allow_html=True)
        st.markdown("**📊 Health Score Trend (Jan – Jun)**")
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
        values = [65, 72, 68, 75, 80, 84]
        import pandas as pd
        df = pd.DataFrame({"Month": months, "Health Score": values})
        st.line_chart(df.set_index("Month"), height=220, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with r:
        st.markdown('<div class="hg-card">', unsafe_allow_html=True)
        st.markdown("**🥧 Risk Factors Distribution**")
        factors = {
            "Lifestyle": 35, "Genetic": 25,
            "Environmental": 20, "Medical History": 15, "Other": 5,
        }
        import pandas as pd
        df2 = pd.DataFrame({"Factor": list(factors.keys()), "Percentage": list(factors.values())})
        st.bar_chart(df2.set_index("Factor"), height=220, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Vital signs ────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="hg-card">', unsafe_allow_html=True)
    st.markdown("**💓 Latest Vital Signs**")
    v1, v2, v3, v4 = st.columns(4)
    v1.metric("Blood Pressure", "120/80 mmHg", "Normal")
    v2.metric("Heart Rate",     "72 bpm",      "+2 bpm")
    v3.metric("Temperature",    "98.6 °F",     "Normal")
    v4.metric("SpO₂",          "98%",         "Normal")
    st.markdown("</div>", unsafe_allow_html=True)


def _metric_card(col, title, value, sub, color, css_cls):
    with col:
        st.markdown(f"""
        <div class="hg-card {css_cls}" style='text-align:center; padding:22px 16px'>
            <div style='color:#888; font-size:.82rem; font-weight:600; text-transform:uppercase;
                        letter-spacing:.06em; margin-bottom:8px'>{title}</div>
            <div style='font-family:Sora,sans-serif; font-size:1.9rem; font-weight:800;
                        color:{color}; line-height:1'>{value}</div>
            <div style='color:#888; font-size:.8rem; margin-top:6px'>{sub}</div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  ASSESSMENT
# ══════════════════════════════════════════════════════════════════════════════
def _page_assessment():
    st.markdown('<p class="section-title">Diabetes Risk Assessment</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">Fill in the form below for a personalised risk evaluation</p>',
                unsafe_allow_html=True)

    with st.form("assessment_form"):
        # ── Personal information ───────────────────────────────────────────────
        st.markdown("#### 👤 Personal Information")
        c1, c2, c3 = st.columns(3)
        age    = c1.number_input("Age (years)",  min_value=1,   max_value=120, value=35, step=1)
        gender = c2.selectbox("Gender", ["Male", "Female", "Other"])
        bmi    = c3.number_input("BMI",           min_value=10.0, max_value=60.0, value=24.5, step=0.1, format="%.1f")

        st.markdown("---")
        # ── Lifestyle factors ──────────────────────────────────────────────────
        st.markdown("#### 🏃 Lifestyle Factors")
        c1, c2, c3 = st.columns(3)
        activity    = c1.number_input("Physical Activity (hrs/week)", min_value=0.0, max_value=40.0, value=5.0, step=0.5)
        sleep       = c2.number_input("Sleep (hrs/night)",            min_value=0.0, max_value=24.0, value=7.0, step=0.5)
        screen_time = c3.number_input("Screen Time (hrs/day)",        min_value=0.0, max_value=24.0, value=6.0, step=0.5)

        c1, c2, c3 = st.columns(3)
        diet_quality = c1.slider("Diet Quality (1–10)",  1, 10, 5)
        stress_level = c2.slider("Stress Level (1–10)",  1, 10, 5)
        smoking      = c3.selectbox("Smoking Status", ["Non-smoker", "Former smoker", "Current smoker"])

        alcohol = st.number_input("Alcohol (drinks/week)", min_value=0.0, max_value=50.0, value=2.0, step=0.5)

        st.markdown("---")
        # ── Medical history ────────────────────────────────────────────────────
        st.markdown("#### 🏥 Medical History")
        c1, c2 = st.columns(2)
        family_history   = c1.selectbox("Family History of Diabetes",
                                        ["No", "Yes (Parents)", "Yes (Siblings)", "Yes (Both)"])
        blood_pressure   = c2.text_input("Blood Pressure (mmHg)", value="120/80",
                                         placeholder="e.g. 120/80")

        c1, c2 = st.columns(2)
        fasting_glucose  = c1.number_input("Fasting Glucose (mg/dL)",  min_value=50.0, max_value=400.0, value=95.0, step=1.0)
        cholesterol      = c2.number_input("Cholesterol (mg/dL)",       min_value=50.0, max_value=500.0, value=180.0, step=1.0)

        st.markdown("<br>", unsafe_allow_html=True)
        submitted = st.form_submit_button("🔍 Assess Diabetes Risk",
                                          use_container_width=True, type="primary")

    if submitted:
        _process_assessment(
            age, gender, bmi, activity, diet_quality, sleep,
            smoking, alcohol, screen_time, stress_level,
            family_history, blood_pressure, fasting_glucose, cholesterol,
        )


def _process_assessment(age, gender, bmi, activity, diet, sleep,
                         smoking, alcohol, screen_time, stress,
                         family_history, blood_pressure, glucose, cholesterol):
    risk_score= _calculate_risk(age, gender, bmi, activity, diet, sleep,
                                            smoking, alcohol, screen_time, stress,
                                            family_history, blood_pressure, glucose, cholesterol)
    health_score         = round(100 - risk_score, 1)
    diabetes_probability = round(risk_score * 0.8, 1)

    # Persist to history
    st.session_state.assessment_history.append({
        "timestamp":            datetime.now().strftime("%Y-%m-%d %H:%M"),
        "age": age, "gender": gender, "bmi": bmi,
        "risk_score":           risk_score,
        "health_score":         health_score,
        "diabetes_probability": diabetes_probability,
    })

    # ── Show results ───────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("## 📊 Assessment Results")

    c1, c2, c3 = st.columns(3)
    risk_color  = _risk_color(risk_score)
    _result_card(c1, "⚠️ Diabetes Risk Score",       f"{risk_score:.1f}%",
                 _risk_status(risk_score),           risk_color)
    _result_card(c2, "💚 Overall Health Score",       f"{health_score:.1f}%",
                 _health_status(health_score),       "#4ECDC4")
    _result_card(c3, "📅 1-Year Diabetes Probability", f"{diabetes_probability:.1f}%",
                 _prob_advice(diabetes_probability), "#45B7D1")

    # Advice block
    if risk_score >= 50:
        st.markdown(f"""
        <div class="alert-danger" style='margin-top:16px'>
            <b>⚠️ Action Required:</b> Your risk score indicates elevated diabetes risk.
            Please consult a healthcare provider as soon as possible.
        </div>
        """, unsafe_allow_html=True)
    elif risk_score >= 25:
        st.markdown(f"""
        <div class="alert-warn" style='margin-top:16px'>
            <b>💡 Recommendation:</b> Consider lifestyle improvements and schedule
            a routine check-up with your doctor.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="alert-ok" style='margin-top:16px'>
            <b>✅ Great news!</b> Your risk score is low. Keep maintaining your healthy lifestyle!
        </div>
        """, unsafe_allow_html=True)

    st.info("📋 This assessment has been saved to your History tab.")


def _result_card(col, title, value, sub, color):
    with col:
        st.markdown(f"""
        <div class="hg-card" style='text-align:center; padding:28px 16px;
             border-top:4px solid {color}'>
            <div style='font-size:.82rem; font-weight:600; color:#888;
                        text-transform:uppercase; letter-spacing:.06em'>{title}</div>
            <div class="big-score" style='color:{color}; margin:10px 0'>{value}</div>
            <div style='color:#555; font-size:.85rem'>{sub}</div>
        </div>
        """, unsafe_allow_html=True)


def _calculate_risk(age, gender, bmi, activity, diet, sleep,
                     smoking, alcohol, screen_time, stress,
                     family_history, blood_pressure, glucose, cholesterol) -> float:
    risk = 0.0
    # Age
    if age > 30:
        risk += min(20, (age - 30) * 0.5)
    # BMI
    if bmi > 25:
        risk += (bmi - 25) * 1.5
    # Family history
    if "Yes" in str(family_history):
        risk += 15
    # Physical activity
    if activity < 3:
        risk += 10
    # Smoking
    if smoking == "Current smoker":
        risk += 8
    elif smoking == "Former smoker":
        risk += 3
    # Diet (higher is better → inverse)
    risk += (10 - diet) * 1.2
    # Stress
    risk += stress * 0.8
    # Glucose
    if glucose > 100:
        risk += (glucose - 100) * 0.3
    # Cholesterol
    if cholesterol > 200:
        risk += (cholesterol - 200) * 0.05
    # Random jitter ±5
    risk += random.uniform(-5, 5)
    return round(min(100.0, max(0.0, risk)), 1)


def _risk_color(score):
    if score < 20: return "#96CEB4"
    if score < 50: return "#FFC145"
    if score < 75: return "#FF6B6B"
    return "#C53030"

def _risk_status(score):
    if score < 20: return "Low Risk"
    if score < 50: return "Moderate Risk"
    if score < 75: return "High Risk"
    return "Very High Risk"

def _health_status(score):
    if score >= 80: return "Excellent Health"
    if score >= 60: return "Good Health"
    if score >= 40: return "Fair Health"
    return "Poor Health"

def _prob_advice(prob):
    if prob < 10:  return "Maintain your healthy lifestyle!"
    if prob < 25:  return "Consider minor lifestyle improvements"
    if prob < 50:  return "Consult a healthcare provider"
    return "Immediate medical consultation recommended"


# ══════════════════════════════════════════════════════════════════════════════
#  HISTORY
# ══════════════════════════════════════════════════════════════════════════════
def _page_history():
    st.markdown('<p class="section-title">Assessment History</p>', unsafe_allow_html=True)
    st.markdown('<p class="section-sub">All your past risk assessments in one place</p>',
                unsafe_allow_html=True)

    history = st.session_state.assessment_history
    if not history:
        st.markdown("""
        <div class="hg-card" style='text-align:center; padding:60px 20px; color:#888'>
            <div style='font-size:3rem'>📋</div>
            <div style='font-size:1.1rem; margin-top:10px'>No assessments yet</div>
            <div style='font-size:.85rem; margin-top:6px'>
                Complete your first assessment from the Assessment tab
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    # Summary metrics
    import pandas as pd
    avg_risk   = sum(a["risk_score"]           for a in history) / len(history)
    avg_health = sum(a["health_score"]         for a in history) / len(history)
    avg_prob   = sum(a["diabetes_probability"] for a in history) / len(history)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Assessments", len(history))
    c2.metric("Avg Risk Score",    f"{avg_risk:.1f}%")
    c3.metric("Avg Health Score",  f"{avg_health:.1f}%")
    c4.metric("Avg Probability",   f"{avg_prob:.1f}%")

    st.markdown("<br>", unsafe_allow_html=True)

    # Trend chart
    df = pd.DataFrame(history)
    if len(df) > 1:
        st.markdown('<div class="hg-card">', unsafe_allow_html=True)
        st.markdown("**📈 Risk Score Trend**")
        st.line_chart(df.set_index("timestamp")[["risk_score", "health_score"]], height=200)
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

    # Individual cards (newest first)
    for i, assessment in enumerate(reversed(history)):
        rc = _risk_color(assessment["risk_score"])
        st.markdown(f"""
        <div class="hg-card" style='margin-bottom:12px'>
            <div style='display:flex; justify-content:space-between; align-items:center'>
                <div>
                    <span style='font-family:Sora,sans-serif; font-weight:700; font-size:1rem;
                                 color:#23239C'>Assessment #{len(history)-i}</span>
                    <span style='margin-left:12px; color:#888; font-size:.82rem'>
                        🕒 {assessment["timestamp"]}
                    </span>
                </div>
            </div>
            <div style='display:flex; gap:30px; margin-top:12px; flex-wrap:wrap'>
                <div>
                    <span style='color:#888; font-size:.75rem'>RISK SCORE</span><br>
                    <span style='font-size:1.4rem; font-weight:700; color:{rc}'>
                        {assessment["risk_score"]:.1f}%
                    </span>
                </div>
                <div>
                    <span style='color:#888; font-size:.75rem'>HEALTH SCORE</span><br>
                    <span style='font-size:1.4rem; font-weight:700; color:#4ECDC4'>
                        {assessment["health_score"]:.1f}%
                    </span>
                </div>
                <div>
                    <span style='color:#888; font-size:.75rem'>DIABETES PROBABILITY</span><br>
                    <span style='font-size:1.4rem; font-weight:700; color:#45B7D1'>
                        {assessment["diabetes_probability"]:.1f}%
                    </span>
                </div>
                <div>
                    <span style='color:#888; font-size:.75rem'>AGE / BMI</span><br>
                    <span style='font-size:1rem; font-weight:600; color:#383838'>
                        {assessment.get("age","—")} yrs / BMI {assessment.get("bmi","—")}
                    </span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if st.button("🗑️ Clear All History"):
        st.session_state.assessment_history = []
        st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  ABOUT
# ══════════════════════════════════════════════════════════════════════════════
def _page_about():
    st.markdown('<p class="section-title">About HealthGuard Pro</p>', unsafe_allow_html=True)
    st.markdown('<div class="hg-card">', unsafe_allow_html=True)
    st.markdown("""
**Welcome to HealthGuard Pro – Your AI-Powered Health Companion**

At HealthGuard Pro, we believe that proactive health management is the key to preventing chronic
diseases and improving quality of life. Our innovative platform combines cutting-edge artificial
intelligence with medical expertise to provide personalised health risk assessments and actionable
insights.

---

### 🌟 Our Mission
To empower individuals with the knowledge and tools they need to take control of their health
journey. We're committed to making advanced health risk assessment accessible to everyone,
breaking down barriers to preventive healthcare through technology.

---

### 🩺 What We Do
HealthGuard Pro specialises in comprehensive diabetes risk assessment and overall health evaluation.
Our sophisticated AI algorithms analyse multiple health parameters including:

- **Personal health metrics** – BMI, age, gender
- **Lifestyle factors** – diet, exercise, sleep patterns
- **Behavioural indicators** – smoking, alcohol, stress levels
- **Family medical history** and genetic predispositions
- **Clinical measurements** – blood pressure, glucose, cholesterol

---

### 🔬 Scientific Foundation
Built on extensive medical research and validated prediction models, HealthGuard Pro incorporates
proven risk factors for diabetes and other chronic conditions. Our algorithms are continuously
refined with the latest medical findings.

---

### 🛡️ Data Privacy & Security
Your health data is sacred. We employ enterprise-grade security measures including end-to-end
encryption, secure storage, and strict compliance with healthcare privacy regulations.

---

### 👥 Our Team
HealthGuard Pro was developed by a multidisciplinary team of physicians, data scientists,
software engineers, and UX designers dedicated to improving preventive healthcare globally.
    """)
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  SERVICES
# ══════════════════════════════════════════════════════════════════════════════
def _page_services():
    st.markdown('<p class="section-title">Our Services</p>', unsafe_allow_html=True)

    services = [
        ("🩺", "Diabetes Risk Prediction",
         "Advanced AI-powered diabetes risk assessment using multiple health parameters, with 1-year probability forecasting and personalised prevention strategies."),
        ("📊", "Comprehensive Health Scoring",
         "Multi-dimensional health evaluation across physical and lifestyle domains with real-time score calculation and progress tracking."),
        ("🔬", "Chronic Disease Risk Assessment",
         "Cardiovascular disease risk evaluation, hypertension assessment, metabolic syndrome screening, and obesity-related health risk analysis."),
        ("📱", "Personalised Health Dashboards",
         "Interactive visualisations of your health metrics, trend analysis, risk factor identification, and customisable health goal tracking."),
        ("🎯", "Customised Lifestyle Recommendations",
         "Tailored exercise plans, personalised nutrition guidance, sleep optimisation strategies, and stress management techniques."),
        ("🏥", "Healthcare Provider Collaboration",
         "Secure data sharing with your medical team, provider dashboard for clinical oversight, and electronic health record compatibility."),
        ("📋", "Preventive Care Planning",
         "Evidence-based prevention strategies, vaccination and screening reminders, health maintenance schedules, and wellness programme recommendations."),
        ("🎓", "Health Literacy Programme",
         "Interactive health education modules, disease prevention workshops, nutritional guidance, and 24/7 virtual health assistant."),
    ]

    c1, c2 = st.columns(2)
    for i, (icon, title, desc) in enumerate(services):
        col = c1 if i % 2 == 0 else c2
        with col:
            st.markdown(f"""
            <div class="hg-card metric-blue" style='margin-bottom:14px; min-height:130px'>
                <div style='font-size:1.6rem'>{icon}</div>
                <div style='font-family:Sora,sans-serif; font-weight:700; font-size:1rem;
                            color:#23239C; margin:6px 0 4px'>{title}</div>
                <div style='color:#555; font-size:.88rem; line-height:1.5'>{desc}</div>
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  CONTACT
# ══════════════════════════════════════════════════════════════════════════════
def _page_contact():
    st.markdown('<p class="section-title">Contact Us</p>', unsafe_allow_html=True)

    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.markdown('<div class="hg-card">', unsafe_allow_html=True)
        st.markdown("""
### 📍 Headquarters
HealthGuard Pro Innovations  
123 Healthcare Avenue, Tech Park District  
**Nairobi, Kenya 00100**

---

### 📧 Email
| Purpose | Address |
|---|---|
| General Inquiries | info@healthguardpro.com |
| Technical Support | support@healthguardpro.com |
| Partnerships | partnerships@healthguardpro.com |
| Careers | careers@healthguardpro.com |

---

### 📱 Phone
- **Main Office:** +254 700 123 456  
- **Customer Support:** +254 700 123 457  
- **Toll-Free:** 0800 123 456

---

### 🕒 Office Hours
| Day | Hours (EAT) |
|---|---|
| Monday – Friday | 8:00 AM – 8:00 PM |
| Saturday | 9:00 AM – 4:00 PM |
| Sunday | 10:00 AM – 2:00 PM |
        """)
        st.markdown("</div>", unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="hg-card">', unsafe_allow_html=True)
        st.markdown("### 👥 Meet the Founding Team")
        team = [
            ("Brian Agwora",  "Platform Dev, Data Scientist & UI/UX",      "brian.ombati@healthguardpro.com"),
            ("Francis Kuhora","Database Designer & Data Analyst",           "francis.kuhora@healthguardpro.com"),
            ("Daniel Juma",   "ML Engineer & Data Analyst",                 "daniel.juma@healthguardpro.com"),
            ("James Maina",   "Medical Informatics & Healthcare Partnerships","james.maina@healthguardpro.com"),
        ]
        for name, role, email in team:
            st.markdown(f"""
            <div style='border-left:3px solid #23239C; padding:8px 14px; margin:10px 0;
                        background:#f7f8ff; border-radius:0 8px 8px 0'>
                <div style='font-weight:700; color:#23239C'>{name}</div>
                <div style='font-size:.82rem; color:#555'>{role}</div>
                <div style='font-size:.78rem; color:#888'>{email}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 🌐 Social Media")
        for platform, url in [("LinkedIn","linkedin.com/company/healthguardpro"),
                               ("Twitter","twitter.com/healthguardpro"),
                               ("GitHub", "github.com/healthguardpro")]:
            st.markdown(f"- **{platform}:** {url}")
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Send message form ──────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="hg-card">', unsafe_allow_html=True)
    st.markdown("### ✉️ Send Us a Message")
    with st.form("contact_form"):
        c1, c2 = st.columns(2)
        fname = c1.text_input("Your Name")
        femail = c2.text_input("Your Email")
        fsubj  = st.text_input("Subject")
        fmsg   = st.text_area("Message", height=120)
        if st.form_submit_button("Send Message", type="primary"):
            if fname and femail and fmsg:
                st.success("✅ Message sent successfully! We'll respond within 24 hours.")
            else:
                st.error("Please fill in all required fields.")
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  NOTIFICATIONS DIALOG
# ══════════════════════════════════════════════════════════════════════════════
@st.dialog("🔔 Notifications", width="large")
def _show_notifications_dialog():
    st.session_state.show_notifications = False
    notifications = [
        ("New Assessment Available", "Math Quiz is now available for you to take.",
         "2 hours ago", False, "info"),
        ("Assessment Completed",
         "You have completed the Science Test with score 95%.",
         "1 day ago", False, "ok"),
        ("System Update",
         "New features have been added to your dashboard.",
         "2 days ago", True, "info"),
        ("Welcome Message",
         "Welcome to HealthGuard Pro!",
         "1 week ago", True, "ok"),
    ]
    for title, message, time_, read, kind in notifications:
        dot = "🔵 " if not read else "⚪ "
        css = f"alert-{kind}"
        st.markdown(f"""
        <div class="{css}" style='margin:8px 0; border-radius:10px; padding:12px 16px'>
            <div style='display:flex; justify-content:space-between'>
                <b>{dot}{title}</b>
                <span style='font-size:.78rem; color:#888'>{time_}</span>
            </div>
            <div style='font-size:.88rem; margin-top:4px'>{message}</div>
        </div>
        """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    if c1.button("Mark All as Read", use_container_width=True):
        st.rerun()
    if c2.button("Close", use_container_width=True):
        st.rerun()
