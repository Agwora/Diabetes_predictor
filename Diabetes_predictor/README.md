# HealthGuard Pro — Streamlit Edition 🏥

AI-powered Diabetes Risk Assessment Platform converted from CustomTkinter to Streamlit.

---

## 📁 Project Structure

```
healthguard_streamlit/
├── app.py              ← Entry point (router: login → home/admin)
├── login_app.py        ← Login, registration, forgot-password pages
├── home_app.py         ← Patient portal (Dashboard, Assessment, History, About, Services, Contact)
├── admin_app.py        ← Admin panel (Dashboard, Patients, Analytics, Notifications, Reports, Users, Settings)
├── requirements.txt    ← Python dependencies
└── .streamlit/
    └── config.toml     ← Theme and server configuration
```

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

The app will open automatically at **http://localhost:8501**

---

## 🔑 Demo Credentials

| Username  | Password   | Role      | Access              |
|-----------|------------|-----------|---------------------|
| `admin`   | `admin123` | Admin     | Full admin panel    |
| `patient` | `pass123`  | Patient   | Patient portal      |
| `doctor`  | `doc123`   | Patient   | Patient portal      |

---

## 🖥️ Features

### Patient Portal (`home_app.py`)
| Tab / Page   | Description |
|---|---|
| **Dashboard**   | Health score cards, trend chart, risk factor distribution, vital signs |
| **Assessment**  | Full 14-field diabetes risk form with instant AI scoring |
| **History**     | All past assessments with trend chart and summary metrics |
| **About**       | Platform description and mission |
| **Services**    | Full services catalogue (8 service cards) |
| **Contact**     | Team info, contact details, contact form |
| **Notifications** | Pop-up notification centre with read/unread status |

### Admin Panel (`admin_app.py`)
| Page | Description |
|---|---|
| **Dashboard**        | KPI cards, recent activity, system alerts, 14-day assessment trend |
| **Patient Records**  | Searchable/filterable patient table with risk colour coding |
| **Risk Analytics**   | Distribution cards, age-group bar chart, monthly trend, risk-factor table |
| **Notifications**    | Broadcast form + notification list with type-colour coding |
| **System Reports**   | 6 report types with format selector and generation button |
| **User Management**  | User table + Add New User dialog with role and status |
| **System Settings**  | AI model config, risk thresholds, notification toggles, database tools |

---

## 🎨 Design System

| Token | Value |
|---|---|
| Primary blue | `#23239C` |
| Accent teal  | `#4ECDC4` |
| Danger red   | `#FF6B6B` |
| Warning amber| `#FFC145` |
| Success green| `#96CEB4` |
| Background   | `#f0f4ff` |
| Fonts        | Sora (headings) · DM Sans (body) |

---

## ⚙️ Extending the App

- **Real ML model**: Replace `_calculate_risk()` in `home_app.py` with your trained model
  (scikit-learn, XGBoost, etc.). Just `import joblib; model = joblib.load("model.pkl")` and call
  `model.predict(...)`.
- **Database**: Replace the in-memory lists with SQLite/PostgreSQL queries.
- **Authentication**: Replace the `USERS` dict in `login_app.py` with a proper auth system
  (e.g. `streamlit-authenticator`, Supabase, or Firebase).
- **Deployment**: Works on Streamlit Community Cloud, Heroku, Railway, or any VPS.
  Just push to GitHub and connect at https://share.streamlit.io

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | Web UI framework |
| `pandas`    | Dataframes for charts and tables |
| `Pillow`    | Image handling (adding images later) |


