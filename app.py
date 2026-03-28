import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import date, datetime, timedelta
from sklearn.ensemble import RandomForestClassifier
import smtplib
from email.mime.text import MIMEText
import re

st.set_page_config(page_title="National Maternal Health Mission Portal", page_icon="🏥", layout="wide")
DB_NAME = "maternal_health_portal.db"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family:'Noto Sans','Segoe UI',sans-serif;
}

.stApp {
    background:#f0f4f8;
    color:#1d2939;
}

.tricolor-bar {
    display:flex;
    height:6px;
    width:100%;
    margin-bottom:0;
}
.tricolor-bar .orange {flex:1;background:#FF9933;}
.tricolor-bar .white {flex:1;background:#FFFFFF;}
.tricolor-bar .green {flex:1;background:#138808;}

.gov-header {
    background:linear-gradient(135deg,#0b2545 0%,#13315c 50%,#0b2545 100%);
    padding:20px 28px;
    border-radius:0 0 16px 16px;
    margin-bottom:16px;
    box-shadow:0 6px 20px rgba(11,37,69,0.25);
    position:relative;
    overflow:hidden;
}
.gov-header::before {
    content:'';
    position:absolute;
    top:0; left:0; right:0;
    height:4px;
    background:linear-gradient(90deg,#FF9933,#FFFFFF,#138808);
}
.gov-header-flex {
    display:flex;
    align-items:center;
    gap:18px;
}
.gov-emblem {
    font-size:44px;
    line-height:1;
}
.gov-header-title {
    font-size:26px;
    font-weight:800;
    color:#fff;
    margin-bottom:2px;
}
.gov-header-subtitle {
    font-size:13px;
    color:#b0c4de;
}
.gov-header-ministry {
    font-size:11px;
    color:#7a9cc6;
    margin-top:4px;
}
.gov-header-badge {
    background:rgba(255,255,255,0.12);
    border:1px solid rgba(255,255,255,0.2);
    border-radius:10px;
    padding:8px 14px;
    text-align:center;
    color:#fff;
}
.gov-header-badge .badge-num {
    font-size:22px;
    font-weight:800;
    color:#FF9933;
}
.gov-header-badge .badge-label {
    font-size:10px;
    color:#b0c4de;
}

.hero-banner {
    background:linear-gradient(135deg,#1a4b8c 0%,#2563eb 50%,#1e40af 100%);
    border-radius:16px;
    padding:32px 28px;
    margin-bottom:18px;
    color:white;
    box-shadow:0 6px 24px rgba(30,64,175,0.2);
}
.hero-title {
    font-size:28px;
    font-weight:800;
    margin-bottom:6px;
}
.hero-subtitle {
    font-size:15px;
    color:#bfdbfe;
    max-width:700px;
}
.hero-stats {
    display:flex;
    gap:20px;
    margin-top:18px;
    flex-wrap:wrap;
}
.hero-stat {
    background:rgba(255,255,255,0.12);
    border:1px solid rgba(255,255,255,0.2);
    border-radius:12px;
    padding:10px 18px;
    text-align:center;
}
.hero-stat-num {
    font-size:24px;
    font-weight:800;
    color:#FF9933;
}
.hero-stat-label {
    font-size:11px;
    color:#bfdbfe;
}

.section-header {
    background:linear-gradient(90deg,#e8f1ff 0%,#ffffff 100%);
    border-left:6px solid #0b5cab;
    border-radius:0 10px 10px 0;
    padding:12px 18px;
    margin:16px 0;
    font-weight:700;
    font-size:18px;
    color:#0b3b78;
}
.section-header-orange {
    background:linear-gradient(90deg,#fff8f0 0%,#ffffff 100%);
    border-left:6px solid #FF9933;
    border-radius:0 10px 10px 0;
    padding:12px 18px;
    margin:16px 0;
    font-weight:700;
    font-size:18px;
    color:#7c4a00;
}

.gov-card {
    background:#fff;
    border:1px solid #d7deea;
    border-radius:14px;
    padding:18px;
    box-shadow:0 4px 14px rgba(16,24,40,0.05);
    margin-bottom:14px;
}
.metric-card {
    background:#fff;
    border:1px solid #d7deea;
    border-radius:14px;
    padding:16px;
    text-align:center;
    box-shadow:0 3px 12px rgba(16,24,40,0.05);
}
.metric-card h3 {
    font-size:28px;
    font-weight:800;
    color:#0b5cab;
    margin:0;
}
.metric-card div {
    font-size:12px;
    color:#667085;
    margin-top:4px;
}

.scheme-card {
    background:linear-gradient(135deg,#fffdf7 0%,#fff9eb 100%);
    border:1px solid #f5d08a;
    border-left:6px solid #c98a00;
    border-radius:14px;
    padding:18px;
    margin-bottom:14px;
}
.scheme-card h4 {
    color:#7c4a00;
    margin-bottom:8px;
    font-size:16px;
}
.scheme-card .amount {
    display:inline-block;
    background:#FF9933;
    color:white;
    padding:3px 12px;
    border-radius:20px;
    font-weight:700;
    font-size:13px;
    margin-bottom:8px;
}

.alert-danger {
    background:#fff4f2;
    border:1px solid #f2b8b5;
    border-left:6px solid #d92d20;
    border-radius:12px;
    padding:14px 18px;
    margin-bottom:12px;
}
.alert-warning {
    background:#fffcf0;
    border:1px solid #fde68a;
    border-left:6px solid #f59e0b;
    border-radius:12px;
    padding:14px 18px;
    margin-bottom:12px;
}
.alert-success {
    background:#ecfdf3;
    border:1px solid #abefc6;
    border-left:6px solid #12b76a;
    border-radius:12px;
    padding:14px 18px;
    margin-bottom:12px;
}
.alert-info {
    background:#eff8ff;
    border:1px solid #b2ddff;
    border-left:6px solid #2e90fa;
    border-radius:12px;
    padding:14px 18px;
    margin-bottom:12px;
}

div.stButton > button,
div.stFormSubmitButton > button {
    background:linear-gradient(90deg,#0b5cab,#2563eb);
    color:white;
    border:none;
    border-radius:10px;
    padding:0.6rem 1.4rem;
    font-weight:700;
}
div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background:linear-gradient(90deg,#084a8d,#1d4ed8);
    color:white;
}

/* SIDEBAR - STRONG CONTRAST */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b2545 0%, #0f3460 100%);
    border-right: 2px solid #1a3a6b;
}
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] .stMarkdown div,
[data-testid="stSidebar"] .stMarkdown span,
[data-testid="stSidebar"] .stCaption,
[data-testid="stSidebar"] .stAlert,
[data-testid="stSidebar"] .stAlert p,
[data-testid="stSidebar"] .stAlert span {
    color: #f8fafc !important;
}
[data-testid="stSidebar"] .stRadio label {
    color: #ffffff !important;
    font-size: 16px !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}
[data-testid="stSidebar"] .stRadio label span,
[data-testid="stSidebar"] .stRadio label p,
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label,
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label span {
    color: #ffffff !important;
    opacity: 1 !important;
}
[data-testid="stSidebar"] .stRadio label:hover,
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover {
    color: #FFCC80 !important;
    background: rgba(255,255,255,0.08);
    border-radius: 8px;
}
[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.15) !important;
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stTextInput label {
    color: #ffffff !important;
    font-weight: 600 !important;
}

/* MAIN LABELS */
.stTextInput label,
.stNumberInput label,
.stDateInput label,
.stSelectbox label,
.stTextArea label,
.stMultiSelect label,
.stSlider label {
    color:#0b2545 !important;
    font-weight:700 !important;
    font-size:14px !important;
    opacity:1 !important;
}

/* MAIN PAGE RADIO */
div[data-testid="stAppViewContainer"] .stRadio > label {
    color:#0b2545 !important;
    font-weight:700 !important;
}
div[data-testid="stAppViewContainer"] .stRadio div[role="radiogroup"] label {
    color:#0b2545 !important;
    font-weight:500 !important;
    opacity:1 !important;
}
div[data-testid="stAppViewContainer"] .stRadio div[role="radiogroup"] label span {
    color:#0b2545 !important;
    opacity:1 !important;
}
div[data-testid="stAppViewContainer"] .stRadio div[role="radiogroup"] p {
    color:#0b2545 !important;
    opacity:1 !important;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    color:#ffffff !important;
    font-weight:500;
}
.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color:#cbd5e1 !important;
    opacity:1 !important;
}

.small-caption {
    color:#667085;
    font-size:13px;
    margin-top:-6px;
    margin-bottom:8px;
}

.gov-footer {
    background:#0b2545;
    color:#f8fafc;
    padding:24px 28px;
    border-radius:16px 16px 0 0;
    margin-top:30px;
    text-align:center;
    font-size:13px;
    line-height:1.8;
    border-top:4px solid #FF9933;
}
.gov-footer div {
    color:#f8fafc !important;
}
.gov-footer .footer-subtext {
    color:#cbd5e1 !important;
    font-size:12px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="tricolor-bar"><div class="orange"></div><div class="white"></div><div class="green"></div></div>
<div class="gov-header">
  <div class="gov-header-flex">
    <div class="gov-emblem">🏥</div>
    <div>
      <div class="gov-header-title">National Maternal Health Mission Portal</div>
      <div class="gov-header-subtitle">Smart Maternal Health & Fitness Platform for Rural Areas</div>
      <div class="gov-header-ministry">Ministry of Health & Family Welfare • Government of India • Digital Health Initiative</div>
    </div>
    <div class="gov-header-badge">
      <div class="badge-num">🇮🇳</div>
      <div class="badge-label">Sewa Aur Suraksha</div>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

def get_conn():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, age INTEGER, phone TEXT, email TEXT,
        village TEXT, district TEXT, state TEXT,
        lmp_date TEXT, pregnancy_confirm_date TEXT, edd_date TEXT,
        current_week INTEGER, trimester TEXT, stage_mode TEXT,
        weight REAL, height REAL, bmi REAL, blood_group TEXT,
        previous_pregnancies INTEGER, previous_complications TEXT,
        delivery_date TEXT, registered_on TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS health_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, log_date TEXT, weight REAL,
        bp_systolic INTEGER, bp_diastolic INTEGER,
        hemoglobin REAL, blood_sugar REAL, temperature REAL,
        symptoms TEXT, water_intake INTEGER, sleep_hours INTEGER, mood TEXT
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS medicine_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, log_date TEXT, medicines_taken TEXT, compliance_percent REAL
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS nutrition_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, log_date TEXT, breakfast TEXT, lunch TEXT, snack TEXT, dinner TEXT, diet_score INTEGER
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS risk_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, assessed_on TEXT, risk_level TEXT,
        probability_low REAL, probability_medium REAL, probability_high REAL
    )""")

    c.execute("""CREATE TABLE IF NOT EXISTS ppd_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, screened_on TEXT, total_score INTEGER, risk_level TEXT
    )""")

    conn.commit()
    conn.close()

init_db()

def calc_pregnancy(lmp_date):
    today = date.today()
    days = (today - lmp_date).days
    week = max(0, days // 7)
    edd = lmp_date + timedelta(days=280)
    if week <= 12:
        tri = "First Trimester"
    elif week <= 26:
        tri = "Second Trimester"
    else:
        tri = "Third Trimester"
    return week, edd, tri

def calc_bmi(w, h_cm):
    h = h_cm / 100
    return round(w / (h * h), 1) if h > 0 else 0

def save_user(d):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""INSERT INTO users (
        name, age, phone, email, village, district, state, lmp_date,
        pregnancy_confirm_date, edd_date, current_week, trimester, stage_mode,
        weight, height, bmi, blood_group, previous_pregnancies,
        previous_complications, delivery_date, registered_on
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", (
        d["name"], d["age"], d["phone"], d["email"], d["village"], d["district"], d["state"],
        d["lmp_date"], d["pregnancy_confirm_date"], d["edd_date"], d["current_week"],
        d["trimester"], d["stage_mode"], d["weight"], d["height"], d["bmi"],
        d["blood_group"], d["previous_pregnancies"], d["previous_complications"],
        d["delivery_date"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    uid = c.lastrowid
    conn.close()
    return uid

def save_health_log(uid, l):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""INSERT INTO health_logs (
        user_id, log_date, weight, bp_systolic, bp_diastolic,
        hemoglobin, blood_sugar, temperature, symptoms,
        water_intake, sleep_hours, mood
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", (
        uid, date.today().strftime("%Y-%m-%d"),
        l["weight"], l["bp_systolic"], l["bp_diastolic"],
        l["hemoglobin"], l["blood_sugar"], l["temperature"],
        ", ".join(l["symptoms"]), l["water_intake"], l["sleep_hours"], l["mood"]
    ))
    conn.commit()
    conn.close()

def save_medicine_log(uid, meds, comp):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO medicine_logs (user_id, log_date, medicines_taken, compliance_percent) VALUES (?, ?, ?, ?)",
              (uid, date.today().strftime("%Y-%m-%d"), ", ".join(meds), comp))
    conn.commit()
    conn.close()

def save_nutrition_log(uid, b, l, s, d, score):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO nutrition_logs (user_id, log_date, breakfast, lunch, snack, dinner, diet_score) VALUES (?, ?, ?, ?, ?, ?, ?)",
              (uid, date.today().strftime("%Y-%m-%d"), ", ".join(b), ", ".join(l), ", ".join(s), ", ".join(d), score))
    conn.commit()
    conn.close()

def save_risk_log(uid, level, p0, p1, p2):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO risk_logs (user_id, assessed_on, risk_level, probability_low, probability_medium, probability_high) VALUES (?, ?, ?, ?, ?, ?)",
              (uid, date.today().strftime("%Y-%m-%d"), level, p0, p1, p2))
    conn.commit()
    conn.close()

def save_ppd_log(uid, score, level):
    conn = get_conn()
    c = conn.cursor()
    c.execute("INSERT INTO ppd_logs (user_id, screened_on, total_score, risk_level) VALUES (?, ?, ?, ?)",
              (uid, date.today().strftime("%Y-%m-%d"), score, level))
    conn.commit()
    conn.close()

def get_counts():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    users = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM health_logs")
    logs = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM risk_logs WHERE risk_level='HIGH RISK'")
    high = c.fetchone()[0]
    conn.close()
    return users, logs, high

def get_users_df():
    conn = get_conn()
    df = pd.read_sql_query("SELECT * FROM users", conn)
    conn.close()
    return df

def get_all_users():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT id, name, phone, district, state, current_week, trimester FROM users ORDER BY id DESC")
    users = c.fetchall()
    conn.close()
    return users

def get_user_by_id(user_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = c.fetchone()
    conn.close()
    return user

def get_user_by_phone(phone):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE phone = ?", (phone,))
    user = c.fetchone()
    conn.close()
    return user

def set_active_user_from_row(row):
    if not row:
        return


        st.session_state["user_id"] = row[0]
        st.session_state["user_data"] = {
            "name": row[1],
            "age": row[2],
            "phone": row[3],
            "email": row[4],
            "village": row[5],
            "district": row[6],
            "state": row[7],
            "lmp_date": row[8],
            "pregnancy_confirm_date": row[9],
            "edd_date": row[10],
            "current_week": row[11],
            "trimester": row[12],
            "stage_mode": row[13],
            "weight": row[14],
            "height": row[15],
            "bmi": row[16],
            "blood_group": row[17],
            "previous_pregnancies": row[18],
            "previous_complications": row[19],
            "delivery_date": row[20]
        }

    def send_email(to_email, name, week, edd):
     sender_email = "maternalcare.guide@gmail.com"
     app_password = "bskujydvmsamuulr"

    subject = "Registration Confirmed - Maternal Health Portal"
    body = f"""
Dear {name},

Your registration on the National Maternal Health Mission Portal is confirmed.

Current Pregnancy Week: Week {week}
Expected Delivery Date: {edd}

Important reminders:
- Take your prescribed medicines regularly
- Attend ANC/PNC visits on time
- Maintain proper nutrition and hydration
- Visit nearest health center if warning signs appear

Regards,
National Maternal Health Mission Portal
"""

    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = sender_email
        msg["To"] = to_email

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, app_password)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e:
        print("Email error:", e)
        return False

if "user_id" not in st.session_state:
    st.session_state["user_id"] = None
if "user_data" not in st.session_state:
    st.session_state["user_data"] = None

@st.cache_resource
def train_model():
    np.random.seed(42)
    n = 1200
    ages = np.random.randint(16, 45, n)
    bmis = np.random.uniform(16, 38, n)
    bp_s = np.random.randint(85, 185, n)
    bp_d = np.random.randint(55, 120, n)
    hb = np.random.uniform(5, 16, n)
    sug = np.random.randint(60, 300, n)
    prev = np.random.choice([0, 1], n, p=[0.7, 0.3])
    wk = np.random.randint(1, 42, n)

    risk = []
    for i in range(n):
        sc = 0
        if ages[i] < 20 or ages[i] > 35:
            sc += 2
        if bmis[i] < 18.5 or bmis[i] > 30:
            sc += 2
        if bp_s[i] > 140:
            sc += 3
        if bp_d[i] > 90:
            sc += 2
        if hb[i] < 7:
            sc += 3
        elif hb[i] < 11:
            sc += 1
        if sug[i] > 200:
            sc += 3
        elif sug[i] > 140:
            sc += 1
        if prev[i] == 1:
            sc += 2
        risk.append(2 if sc >= 6 else 1 if sc >= 3 else 0)

    X = np.column_stack([ages, bmis, bp_s, bp_d, hb, sug, prev, wk])
    y = np.array(risk)
    model = RandomForestClassifier(n_estimators=120, random_state=42, class_weight="balanced")
    model.fit(X, y)
    return model

risk_model = train_model()

st.sidebar.markdown("### 🇮🇳 Portal Services")
st.sidebar.markdown("---")
page = st.sidebar.radio("Navigate to:", [
    "🏠 Home",
    "📝 Register Beneficiary",
    "🤰 Maternal Journey",
    "💓 Health Tracker",
    "💊 Medicine Tracker",
    "🥗 Nutrition Guide",
    "🤖 Risk Assessment",
    "📅 Checkup Schedule",
    "🏛️ Government Benefits",
    "👶 Post-Delivery Care",
    "🧠 PPD Screening",
    "📊 Dashboard"
])

st.sidebar.markdown("---")
if st.session_state["user_data"]:
    ud = st.session_state["user_data"]
    st.sidebar.success(f"👤 {ud['name']}")
    st.sidebar.caption(f"📍 {ud['district']}, {ud['state']}")
    st.sidebar.caption(f"📅 Week {ud.get('current_week','-')} • {ud.get('trimester','-')}")
else:
    st.sidebar.info("No beneficiary registered yet")

st.sidebar.markdown("---")
st.sidebar.markdown("### Load Beneficiary")

all_users = get_all_users()
if all_users:
    user_options = {f"{u[1]} | {u[2]} | {u[3]}": u[0] for u in all_users}
    selected_user_label = st.sidebar.selectbox("Select saved beneficiary", ["-- Select --"] + list(user_options.keys()))
    if selected_user_label != "-- Select --":
        selected_user_id = user_options[selected_user_label]
        if st.sidebar.button("Load Selected Beneficiary"):
            row = get_user_by_id(selected_user_id)
            set_active_user_from_row(row)
            st.sidebar.success("Beneficiary loaded successfully")

    search_phone = st.sidebar.text_input("Search by Phone", placeholder="Enter 10-digit phone")
    if st.sidebar.button("Search Beneficiary"):
        row = get_user_by_phone(search_phone.strip())
        if row:
            set_active_user_from_row(row)
            st.sidebar.success("Beneficiary found and loaded")
        else:
            st.sidebar.error("No beneficiary found with this phone number")
else:
    st.sidebar.caption("No saved beneficiaries found")

st.sidebar.markdown("---")
st.sidebar.caption("📞 Helpline: 104")
st.sidebar.caption("🚑 Emergency: 108")

if page == "🏠 Home":
    users, logs, high = get_counts()
    st.markdown(f"""
    <div class="hero-banner">
        <div class="hero-title">From Pregnancy to Recovery — Powered by Data</div>
        <div class="hero-subtitle">A comprehensive digital platform supporting pregnant women and new mothers in rural areas with health tracking, AI risk assessment, nutrition guidance, medicine compliance, government scheme integration, and postnatal support.</div>
        <div class="hero-stats">
            <div class="hero-stat"><div class="hero-stat-num">{users}</div><div class="hero-stat-label">Registered Women</div></div>
            <div class="hero-stat"><div class="hero-stat-num">{logs}</div><div class="hero-stat-label">Health Logs</div></div>
            <div class="hero-stat"><div class="hero-stat-num">{high}</div><div class="hero-stat-label">High Risk Cases</div></div>
            <div class="hero-stat"><div class="hero-stat-num">5</div><div class="hero-stat-label">Schemes Linked</div></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

elif page == "📝 Register Beneficiary":
    st.markdown('<div class="section-header">Beneficiary Registration Form</div>', unsafe_allow_html=True)
    st.markdown('<div class="gov-card"><b>Instructions:</b> Please enter all required details clearly. Fields marked with * are mandatory.</div>', unsafe_allow_html=True)

    with st.form("registration_form", clear_on_submit=False):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("##### Personal Information")
            st.markdown('<div class="small-caption">Enter beneficiary identity and contact details.</div>', unsafe_allow_html=True)
            name = st.text_input("Full Name *", placeholder="Enter beneficiary full name")
            age = st.number_input("Age", 15, 50, 24)
            phone = st.text_input("Phone Number *", placeholder="Enter 10-digit mobile number", max_chars=10)
            email = st.text_input("Email Address *", placeholder="Enter active email address")
            village = st.text_input("Village / Town", placeholder="Enter village or town name")
            district = st.text_input("District", placeholder="Enter district name")
            state = st.selectbox("State", ["Uttar Pradesh","Bihar","Madhya Pradesh","Rajasthan","Jharkhand","Odisha","Chhattisgarh","Assam","West Bengal","Maharashtra","Other"])

        with col2:
            st.markdown("##### Medical Information")
            st.markdown('<div class="small-caption">Enter pregnancy or post-delivery related medical details.</div>', unsafe_allow_html=True)
            stage_mode = st.selectbox("Current Stage", ["Pregnancy", "Post-Delivery"])
            if stage_mode == "Pregnancy":
                lmp_date = st.date_input("Last Menstrual Period (LMP)")
                confirm_date = st.date_input("Pregnancy Confirmation Date")
                delivery_date = None
                week, edd, tri = calc_pregnancy(lmp_date)
            else:
                delivery_date = st.date_input("Delivery Date")
                lmp_date = date.today()
                confirm_date = date.today()
                week = 0
                edd = delivery_date
                tri = "Post-Delivery"

            height = st.number_input("Height (cm)", 120, 210, 155)
            weight = st.number_input("Weight (kg)", 30.0, 160.0, 55.0, 0.5)
            blood_group = st.selectbox("Blood Group", ["A+","A-","B+","B-","O+","O-","AB+","AB-","Don't know"])
            prev_preg = st.number_input("Previous Pregnancies", 0, 10, 0)
            prev_comp = st.selectbox("Previous Complications", ["No","High BP","Diabetes","Miscarriage","C-Section","Other"])

        bmi = calc_bmi(weight, height)
        st.markdown(f'<div class="alert-info"><b>Auto-Calculated:</b> BMI = {bmi} | Week = {week if stage_mode=="Pregnancy" else "Post-Delivery"} | Stage = {tri} | EDD = {edd}</div>', unsafe_allow_html=True)
        submitted = st.form_submit_button("✅ Complete Registration")

    if submitted:
        name = name.strip()
        phone = phone.strip()
        email = email.strip()

        missing = []
        if not name:
            missing.append("Full Name")
        if not phone:
            missing.append("Phone Number")
        if not email:
            missing.append("Email Address")

        if missing:
            st.markdown(f'<div class="alert-danger"><b>Error:</b> Please fill the following required fields: {", ".join(missing)}</div>', unsafe_allow_html=True)
        elif not phone.isdigit() or len(phone) != 10:
            st.markdown('<div class="alert-danger"><b>Error:</b> Phone Number must be exactly 10 digits.</div>', unsafe_allow_html=True)
        elif not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email):
            st.markdown('<div class="alert-danger"><b>Error:</b> Please enter a valid email address.</div>', unsafe_allow_html=True)
        else:
            data = {
                "name": name, "age": age, "phone": phone, "email": email,
                "village": village, "district": district, "state": state,
                "lmp_date": str(lmp_date), "pregnancy_confirm_date": str(confirm_date),
                "edd_date": str(edd), "current_week": week, "trimester": tri,
                "stage_mode": stage_mode, "weight": weight, "height": height, "bmi": bmi,
                "blood_group": blood_group, "previous_pregnancies": prev_preg,
                "previous_complications": prev_comp, "delivery_date": str(delivery_date) if delivery_date else None
            }

            uid = save_user(data)
            st.session_state["user_id"] = uid
            st.session_state["user_data"] = data

            st.markdown('<div class="alert-success"><b>✅ Registration Successful!</b><br>Beneficiary has been registered in the system.</div>', unsafe_allow_html=True)
            sent = send_email(email, name, week, str(edd))
            if sent:
                st.markdown('<div class="alert-info">📧 Confirmation email sent successfully.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="alert-info">Registration completed. Email sending is not configured yet.</div>', unsafe_allow_html=True)

elif page == "🤰 Maternal Journey":
    st.markdown('<div class="section-header">Trimester-Wise Maternal Journey Guide</div>', unsafe_allow_html=True)
    user = st.session_state["user_data"]
    if not user:
        st.markdown('<div class="alert-warning">Please register or load a beneficiary first.</div>', unsafe_allow_html=True)
    else:
        wk = user["current_week"]
        st.markdown(f'<div class="gov-card"><b>Beneficiary:</b> {user["name"]} | <b>Week:</b> {wk} | <b>Stage:</b> {user["trimester"]}</div>', unsafe_allow_html=True)
        if user["stage_mode"] == "Post-Delivery":
            st.markdown('<div class="alert-info"><b>Post-Delivery Mode:</b> Focus on mother recovery, breastfeeding, newborn vaccines, and postpartum mental health.</div>', unsafe_allow_html=True)
        else:
            if wk <= 12:
                msg = "Start folic acid, complete early tests, register at nearest PHC, learn warning symptoms."
            elif wk <= 26:
                msg = "Focus on nutrition, weight gain, anomaly scan, glucose test, safe exercise, and calcium."
            else:
                msg = "Prepare for delivery, monitor danger signs, complete final ANC visits, keep documents ready."
            st.markdown(f'<div class="gov-card"><h4>Current Guidance</h4><p>{msg}</p></div>', unsafe_allow_html=True)

elif page == "💓 Health Tracker":
    st.markdown('<div class="section-header">Daily Health Monitoring</div>', unsafe_allow_html=True)
    user = st.session_state["user_data"]
    if not user:
        st.markdown('<div class="alert-warning">Please register or load a beneficiary first.</div>', unsafe_allow_html=True)
    else:
        c1, c2, c3 = st.columns(3)
        with c1:
            weight = st.number_input("Weight (kg)", 30.0, 160.0, float(user["weight"]), 0.5)
            temperature = st.number_input("Temperature (°F)", 95.0, 105.0, 98.6, 0.1)
        with c2:
            bp_sys = st.number_input("BP Systolic", 70, 220, 120)
            bp_dia = st.number_input("BP Diastolic", 40, 140, 80)
        with c3:
            hemoglobin = st.number_input("Hemoglobin (g/dL)", 4.0, 18.0, 11.0, 0.1)
            blood_sugar = st.number_input("Blood Sugar (mg/dL)", 50.0, 400.0, 100.0, 1.0)

        symptoms = st.multiselect("Symptoms Today", [
            "Headache","Swelling","Bleeding","Blurred vision","Severe nausea","Chest pain",
            "Reduced baby movement","Fever","Painful urination","Back pain","Difficulty breathing","No symptoms"
        ])
        c4, c5, c6 = st.columns(3)
        with c4:
            water = st.slider("Water (glasses)", 0, 15, 8)
        with c5:
            sleep = st.slider("Sleep (hours)", 0, 14, 7)
        with c6:
            mood = st.selectbox("Mood", ["Very Sad","Sad","Okay","Good","Very Happy"])

        if st.button("💾 Save Health Log"):
            log = {
                "weight": weight, "bp_systolic": bp_sys, "bp_diastolic": bp_dia,
                "hemoglobin": hemoglobin, "blood_sugar": blood_sugar,
                "temperature": temperature, "symptoms": symptoms,
                "water_intake": water, "sleep_hours": sleep, "mood": mood
            }
            save_health_log(st.session_state["user_id"], log)
            st.markdown('<div class="alert-success">Health log saved.</div>', unsafe_allow_html=True)

elif page == "💊 Medicine Tracker":
    st.markdown('<div class="section-header">Medicine & Supplement Compliance</div>', unsafe_allow_html=True)
    user = st.session_state["user_data"]
    if not user:
        st.markdown('<div class="alert-warning">Please register or load a beneficiary first.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="gov-card"><b>Beneficiary:</b> {user["name"]} | <b>Current Stage:</b> {user["stage_mode"]} | <b>Week:</b> {user["current_week"]}</div>', unsafe_allow_html=True)

        if user["stage_mode"] == "Post-Delivery":
            medicines = [
                {"name": "Iron Supplement", "dose": "1 tablet", "time": "Night", "why": "Recovery after delivery"},
                {"name": "Calcium", "dose": "500 mg", "time": "Morning", "why": "Breastfeeding and bone support"},
                {"name": "Vitamin A", "dose": "As prescribed", "time": "As advised", "why": "Postnatal recovery"}
            ]
        else:
            wk = user["current_week"]
            if wk <= 12:
                medicines = [
                    {"name": "Folic Acid", "dose": "400 mcg", "time": "Morning after breakfast", "why": "Supports baby brain and spine development"},
                    {"name": "Iron + Folic Acid (IFA)", "dose": "1 tablet", "time": "Night after dinner", "why": "Prevents anemia"}
                ]
            elif wk <= 26:
                medicines = [
                    {"name": "Iron + Folic Acid (IFA)", "dose": "1 tablet", "time": "Night after dinner", "why": "Blood health"},
                    {"name": "Calcium", "dose": "500 mg", "time": "Morning", "why": "Bone development"},
                    {"name": "Vitamin D", "dose": "As prescribed", "time": "With meals", "why": "Helps calcium absorption"}
                ]
            else:
                medicines = [
                    {"name": "Iron + Folic Acid (IFA)", "dose": "1 tablet", "time": "Night after dinner", "why": "Continue for blood health"},
                    {"name": "Calcium", "dose": "500 mg", "time": "Morning", "why": "Late pregnancy support"},
                    {"name": "TT Vaccination Reminder", "dose": "As scheduled", "time": "Health center", "why": "Tetanus protection"}
                ]

        taken_count = 0
        for i, med in enumerate(medicines):
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(f"""
                <div class="gov-card">
                    <b>{med['name']}</b><br>
                    Dose: {med['dose']}<br>
                    When: {med['time']}<br>
                    Why: {med['why']}
                </div>
                """, unsafe_allow_html=True)
            with c2:
                if st.checkbox("Taken", key=f"med_{i}"):
                    taken_count += 1

        if st.button("💾 Save Medicine Compliance"):
            compliance = (taken_count / len(medicines)) * 100 if medicines else 0
            medicines_taken = [med["name"] for i, med in enumerate(medicines) if st.session_state.get(f"med_{i}", False)]
            save_medicine_log(st.session_state["user_id"], medicines_taken, compliance)

            if compliance == 100:
                st.markdown('<div class="alert-success">Excellent compliance. All medicines taken.</div>', unsafe_allow_html=True)
            elif compliance >= 50:
                st.markdown('<div class="alert-warning">Partial compliance. Some medicines were missed.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="alert-danger">Low compliance. Please take medicines regularly.</div>', unsafe_allow_html=True)

elif page == "🥗 Nutrition Guide":
    st.markdown('<div class="section-header">Nutrition Guide & Food Logger</div>', unsafe_allow_html=True)
    user = st.session_state["user_data"]
    if not user:
        st.markdown('<div class="alert-warning">Please register or load a beneficiary first.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="gov-card"><b>Beneficiary:</b> {user["name"]} | <b>Stage:</b> {user["stage_mode"]} | <b>Week:</b> {user["current_week"]}</div>', unsafe_allow_html=True)

        if user["stage_mode"] == "Post-Delivery":
            st.markdown('<div class="alert-info"><b>Recommended Focus:</b> Recovery nutrition, hydration, iron, calcium, and breastfeeding support foods.</div>', unsafe_allow_html=True)
        else:
            wk = user["current_week"]
            if wk <= 12:
                st.markdown('<div class="alert-info"><b>Recommended Focus:</b> Folic acid, iron, light foods for nausea, fruits, and hydration.</div>', unsafe_allow_html=True)
            elif wk <= 26:
                st.markdown('<div class="alert-info"><b>Recommended Focus:</b> Protein, calcium, iron, milk, eggs, dal, curd, green vegetables.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="alert-info"><b>Recommended Focus:</b> Iron, hydration, protein, energy-rich foods, fruits, and calcium.</div>', unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["Food Log", "Nutrition Advice"])
        with tab1:
            breakfast = st.multiselect("Breakfast", ["Roti","Paratha","Poha","Upma","Daliya","Egg","Milk","Banana","Apple","Sprouts","Curd"])
            lunch = st.multiselect("Lunch", ["Rice","Roti","Dal","Rajma","Green leafy vegetables","Mixed vegetables","Curd","Egg","Fish","Chicken"])
            snack = st.multiselect("Snack", ["Fruit","Milk","Roasted chana","Peanuts","Sprouts","Juice","Dry fruits"])
            dinner = st.multiselect("Dinner", ["Roti","Rice","Dal","Sabzi","Khichdi","Curd","Egg","Soup","Fruit","Milk"])

            if st.button("🔍 Analyze Nutrition"):
                foods = breakfast + lunch + snack + dinner
                protein_foods = {"Dal","Rajma","Egg","Milk","Curd","Fish","Chicken","Sprouts"}
                iron_foods = {"Green leafy vegetables","Dal","Rajma","Dry fruits","Peanuts","Sprouts"}
                calcium_foods = {"Milk","Curd"}
                vitamin_foods = {"Fruit","Apple","Banana","Juice","Green leafy vegetables","Mixed vegetables"}
                carb_foods = {"Rice","Roti","Paratha","Poha","Upma","Daliya","Khichdi"}

                has_protein = any(f in protein_foods for f in foods)
                has_iron = any(f in iron_foods for f in foods)
                has_calcium = any(f in calcium_foods for f in foods)
                has_vitamins = any(f in vitamin_foods for f in foods)
                has_carbs = any(f in carb_foods for f in foods)

                score = sum([has_protein, has_iron, has_calcium, has_vitamins, has_carbs])
                save_nutrition_log(st.session_state["user_id"], breakfast, lunch, snack, dinner, score)

                if score == 5:
                    st.markdown('<div class="alert-success">Diet Score: 5/5 — Excellent nutrition balance.</div>', unsafe_allow_html=True)
                elif score >= 3:
                    st.markdown(f'<div class="alert-warning">Diet Score: {score}/5 — Good, but improvement needed.</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="alert-danger">Diet Score: {score}/5 — Major nutrition gaps present.</div>', unsafe_allow_html=True)

        with tab2:
            st.markdown("""
            <div class="gov-card">
            <h4>Suggested Foods</h4>
            <ul>
            <li>Protein: Dal, eggs, milk, curd, sprouts</li>
            <li>Iron: Green leafy vegetables, jaggery, dates, rajma</li>
            <li>Calcium: Milk, curd, paneer</li>
            <li>Vitamin C: Orange, lemon, tomato, amla</li>
            <li>Hydration: 8-10 glasses water daily</li>
            </ul>
            </div>
            """, unsafe_allow_html=True)

elif page == "🤖 Risk Assessment":
    st.markdown('<div class="section-header">AI-Powered Pregnancy Risk Assessment</div>', unsafe_allow_html=True)

    user = st.session_state["user_data"]
    if not user:
        st.markdown('<div class="alert-warning">Please register or load a beneficiary first.</div>', unsafe_allow_html=True)
    else:
        default_age = user["age"]
        default_weight = float(user["weight"])
        default_height = int(user["height"])
        default_week = user["current_week"] if user["stage_mode"] == "Pregnancy" else 1
        default_prev = "Yes" if user["previous_complications"] != "No" else "No"

        st.markdown(f'''
        <div class="gov-card">
            <b>Beneficiary:</b> {user["name"]}<br>
            <b>Current Stage:</b> {user["stage_mode"]}<br>
            <b>District:</b> {user["district"]}, {user["state"]}
        </div>
        ''', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age", 15, 50, default_age, key="risk_age")
            weight = st.number_input("Weight (kg)", 30.0, 160.0, default_weight, key="risk_weight")
            height = st.number_input("Height (cm)", 120, 210, default_height, key="risk_height")
            bp_s = st.number_input("BP Systolic", 70, 220, 120, key="risk_bp_s")
        with col2:
            bp_d = st.number_input("BP Diastolic", 40, 140, 80, key="risk_bp_d")
            hb = st.number_input("Hemoglobin (g/dL)", 4.0, 18.0, 11.0, key="risk_hb")
            sugar = st.number_input("Blood Sugar (mg/dL)", 50.0, 400.0, 100.0, key="risk_sugar")
            week = st.number_input("Pregnancy Week", 1, 42, max(1, default_week), key="risk_week")

        prev = st.selectbox("Previous Complications?", ["No", "Yes"], index=1 if default_prev == "Yes" else 0, key="risk_prev")

        bmi = calc_bmi(weight, height)
        st.markdown(f'<div class="alert-info"><b>Calculated BMI:</b> {bmi}</div>', unsafe_allow_html=True)

        if st.button("🔍 Predict Risk Level"):
            X = np.array([[age, bmi, bp_s, bp_d, hb, sugar, 1 if prev == "Yes" else 0, week]])
            pred = risk_model.predict(X)[0]
            probs = risk_model.predict_proba(X)[0]

            labels = {0: "LOW RISK", 1: "MEDIUM RISK", 2: "HIGH RISK"}
            label = labels[pred]

            save_risk_log(st.session_state["user_id"], label, probs[0], probs[1], probs[2])

            if pred == 2:
                st.markdown('<div class="alert-danger"><b>HIGH RISK</b> — Immediate consultation at nearest health facility is strongly recommended.</div>', unsafe_allow_html=True)
            elif pred == 1:
                st.markdown('<div class="alert-warning"><b>MEDIUM RISK</b> — Closer monitoring and doctor visit are advised.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="alert-success"><b>LOW RISK</b> — Continue routine care, medicines, and ANC visits.</div>', unsafe_allow_html=True)

            fig = go.Figure(data=[go.Bar(
                x=["Low Risk", "Medium Risk", "High Risk"],
                y=[probs[0]*100, probs[1]*100, probs[2]*100],
                marker_color=["#12b76a", "#f79009", "#d92d20"],
                text=[f"{p*100:.1f}%" for p in probs],
                textposition="auto"
            )])
            fig.update_layout(height=380, title="Risk Probability Distribution", yaxis_title="Probability (%)")
            st.plotly_chart(fig, use_container_width=True)

            st.markdown('<div class="section-header-orange">Risk Factor Summary</div>', unsafe_allow_html=True)

            factors = []
            if age < 20:
                factors.append("Age below 20 increases pregnancy risk.")
            elif age > 35:
                factors.append("Age above 35 increases pregnancy risk.")
            else:
                factors.append("Age is in acceptable range.")

            if bmi < 18.5:
                factors.append(f"BMI {bmi} indicates underweight condition.")
            elif bmi > 30:
                factors.append(f"BMI {bmi} indicates obesity.")
            elif bmi > 25:
                factors.append(f"BMI {bmi} indicates overweight condition.")
            else:
                factors.append(f"BMI {bmi} is in healthy range.")

            if bp_s > 140 or bp_d > 90:
                factors.append("Blood pressure is high — risk of preeclampsia.")
            elif bp_s > 130 or bp_d > 85:
                factors.append("Blood pressure is slightly elevated.")
            else:
                factors.append("Blood pressure is normal.")

            if hb < 7:
                factors.append("Severe anemia detected.")
            elif hb < 11:
                factors.append("Mild anemia detected.")
            else:
                factors.append("Hemoglobin level is normal.")

            if sugar > 200:
                factors.append("Very high blood sugar — gestational diabetes likely.")
            elif sugar > 140:
                factors.append("Elevated blood sugar — monitor closely.")
            else:
                factors.append("Blood sugar is normal.")

            for f in factors:
                st.write("- " + f)

elif page == "📅 Checkup Schedule":
    st.markdown('<div class="section-header">Antenatal & Postnatal Checkup Schedule</div>', unsafe_allow_html=True)
    anc = pd.DataFrame({
        "Visit": ["ANC 1","ANC 2","ANC 3","ANC 4"],
        "When": ["Before 12 weeks","14–26 weeks","28–32 weeks","36 weeks onward"],
        "Services": [
            "Registration, blood tests, BP, weight",
            "Ultrasound, glucose test, TT injection",
            "Hemoglobin, BP, fetal position check",
            "Birth preparedness, final checks"
        ]
    })
    pnc = pd.DataFrame({
        "Visit": ["PNC 1","PNC 2","PNC 3"],
        "When": ["Within 48 hrs of delivery","Day 3–7","Day 42"],
        "Services": [
            "Mother & newborn check",
            "Breastfeeding and healing check",
            "Full postnatal review"
        ]
    })
    c1, c2 = st.columns(2)
    with c1:
        st.dataframe(anc, use_container_width=True, hide_index=True)
    with c2:
        st.dataframe(pnc, use_container_width=True, hide_index=True)

elif page == "🏛️ Government Benefits":
    st.markdown('<div class="section-header">Government Scheme Eligibility & Benefits</div>', unsafe_allow_html=True)
    user = st.session_state["user_data"]

    if not user:
        st.markdown('<div class="alert-warning">Please register or load a beneficiary first.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'''
        <div class="gov-card">
            <b>Beneficiary:</b> {user["name"]}<br>
            <b>District:</b> {user["district"]}, {user["state"]}<br>
            <b>Current Stage:</b> {user["stage_mode"]}<br>
            <b>Pregnancy Week:</b> {user["current_week"] if user["stage_mode"]=="Pregnancy" else "Post-Delivery"}
        </div>
        ''', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            area = st.selectbox("Area Type", ["Rural", "Urban"])
            income = st.selectbox("Family Annual Income", ["Below 1 Lakh (BPL)", "1-3 Lakh", "3-5 Lakh", "Above 5 Lakh"])
            first_baby = st.selectbox("Is this first live birth?", ["Yes", "No"])
        with col2:
            delivery = st.selectbox("Planned Delivery Place", ["Government Hospital", "Private Hospital", "Not Decided"])
            has_aadhar = st.selectbox("Has Aadhaar Card?", ["Yes", "No"])
            has_bank = st.selectbox("Has Bank Account?", ["Yes", "No"])

        if st.button("Check Government Benefits"):
            total_cash = 0
            st.markdown('<div class="section-header-orange">Eligible Schemes</div>', unsafe_allow_html=True)

            if area == "Rural" or income == "Below 1 Lakh (BPL)":
                total_cash += 1400 if area == "Rural" else 1000
                st.markdown(f"""
                <div class="scheme-card">
                    <h4>1. Janani Suraksha Yojana (JSY)</h4>
                    <div class="amount">₹{1400 if area == "Rural" else 1000}</div>
                    <p><b>Why Eligible:</b> Rural/BPL mothers are eligible for institutional delivery support.</p>
                    <p><b>Benefit:</b> Cash assistance for delivery in a government health facility.</p>
                    <p><b>Documents Required:</b> Aadhaar, MCP card, bank account details</p>
                    <p><b>Next Step:</b> Register through ASHA worker or nearest government hospital.</p>
                </div>
                """, unsafe_allow_html=True)

            if first_baby == "Yes":
                total_cash += 5000
                st.markdown("""
                <div class="scheme-card">
                    <h4>2. Pradhan Mantri Matru Vandana Yojana (PMMVY)</h4>
                    <div class="amount">₹5,000</div>
                    <p><b>Why Eligible:</b> First live birth beneficiary.</p>
                    <p><b>Benefit:</b> Cash transfer in installments for maternal care and nutrition.</p>
                    <p><b>Documents Required:</b> Aadhaar, bank passbook, MCP card, registration proof</p>
                    <p><b>Next Step:</b> Apply through Anganwadi center or health department channel.</p>
                </div>
                """, unsafe_allow_html=True)

            if delivery == "Government Hospital":
                st.markdown("""
                <div class="scheme-card">
                    <h4>3. Janani Shishu Suraksha Karyakram (JSSK)</h4>
                    <div class="amount">Free Services</div>
                    <p><b>Why Eligible:</b> Planned institutional delivery in government hospital.</p>
                    <p><b>Benefit:</b> Free delivery, C-section if required, free medicines, diagnostics, blood, diet, and transport.</p>
                    <p><b>Documents Required:</b> MCP card, health registration details</p>
                    <p><b>Next Step:</b> Confirm delivery plan with nearest PHC / government hospital.</p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("""
            <div class="scheme-card">
                <h4>4. Poshan Abhiyaan</h4>
                <div class="amount">Nutrition Support</div>
                <p><b>Why Eligible:</b> Pregnant and lactating women are priority beneficiaries.</p>
                <p><b>Benefit:</b> Supplementary nutrition, take-home ration, counseling through Anganwadi.</p>
                <p><b>Documents Required:</b> Pregnancy registration / local health records</p>
                <p><b>Next Step:</b> Contact nearest Anganwadi center for enrollment.</p>
            </div>
            """, unsafe_allow_html=True)

            if income in ["Below 1 Lakh (BPL)", "1-3 Lakh"]:
                st.markdown("""
                <div class="scheme-card">
                    <h4>5. Ayushman Bharat (PM-JAY)</h4>
                    <div class="amount">Up to ₹5 Lakh Coverage</div>
                    <p><b>Why Eligible:</b> Lower income household may qualify under PM-JAY.</p>
                    <p><b>Benefit:</b> Hospitalization and treatment coverage for eligible families.</p>
                    <p><b>Documents Required:</b> Aadhaar, ration card, family eligibility verification</p>
                    <p><b>Next Step:</b> Check eligibility at PM-JAY portal or local health office.</p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown('<div class="section-header">Readiness Checklist</div>', unsafe_allow_html=True)
            if has_aadhar == "No":
                st.markdown('<div class="alert-warning">Aadhaar card is missing. Many schemes require identity proof.</div>', unsafe_allow_html=True)
            if has_bank == "No":
                st.markdown('<div class="alert-warning">Bank account is missing. Cash benefits may require bank transfer.</div>', unsafe_allow_html=True)

            st.markdown(f'''
            <div class="alert-success">
                <b>Total Estimated Direct Cash Benefit: ₹{total_cash:,}+</b><br>
                Additional non-cash support such as free medicines, diagnostics, transport, and nutrition services may also apply.
            </div>
            ''', unsafe_allow_html=True)

elif page == "👶 Post-Delivery Care":
    st.markdown('<div class="section-header">Mother & Newborn Postnatal Care</div>', unsafe_allow_html=True)

    user = st.session_state["user_data"]
    if not user:
        st.markdown('<div class="alert-warning">Please register or load a beneficiary first.</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'''
        <div class="gov-card">
            <b>Beneficiary:</b> {user["name"]}<br>
            <b>Current Stage:</b> {user["stage_mode"]}<br>
            <b>District:</b> {user["district"]}, {user["state"]}
        </div>
        ''', unsafe_allow_html=True)

        if user["stage_mode"] != "Post-Delivery":
            st.markdown('<div class="alert-warning">This section is mainly intended for mothers after delivery. You may still use it for demonstration.</div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="gov-card">
            <h4>Post-Delivery Support Checklist</h4>
            <ul>
                <li>Monitor bleeding, fever, and wound healing</li>
                <li>Ensure breastfeeding support and hydration</li>
                <li>Continue iron and calcium supplements</li>
                <li>Track newborn vaccination status</li>
                <li>Attend PNC visits within 48 hours, 3–7 days, and 42 days</li>
                <li>Watch for emotional distress and depression symptoms</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            bleeding = st.selectbox("Bleeding Status", ["Normal", "Heavy", "Irregular"])
            feeding = st.selectbox("Breastfeeding Status", ["Going well", "Difficulty latching", "Low milk supply", "Not started"])
            wound = st.selectbox("Wound / Stitch Healing", ["Healing well", "Some pain", "Infection signs", "Not applicable"])
        with col2:
            fever = st.selectbox("Fever", ["No", "Yes"])
            baby_weight = st.selectbox("Baby Weight Gain", ["Normal", "Slow", "Not sure"])
            baby_vacc = st.multiselect("Newborn Vaccines Given", ["BCG", "OPV-0", "Hepatitis B Birth Dose"])

        if st.button("📋 Review Postnatal Status"):
            alerts = []

            if bleeding != "Normal":
                alerts.append(("alert-warning", "Abnormal bleeding may need medical review."))
            if feeding != "Going well":
                alerts.append(("alert-warning", "Breastfeeding support or counseling may be needed."))
            if wound == "Infection signs":
                alerts.append(("alert-danger", "Possible wound infection. Visit a doctor immediately."))
            elif wound == "Some pain":
                alerts.append(("alert-warning", "Monitor wound pain and consult if it increases."))
            if fever == "Yes":
                alerts.append(("alert-danger", "Postnatal fever should be evaluated immediately."))
            if baby_weight == "Slow":
                alerts.append(("alert-warning", "Slow baby weight gain. Check feeding adequacy and consult health worker."))
            if len(baby_vacc) == 0:
                alerts.append(("alert-warning", "No newborn vaccines marked. Please review immunization schedule."))

            if alerts:
                for cls, msg in alerts:
                    st.markdown(f'<div class="{cls}">{msg}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="alert-success">Postnatal status looks stable for both mother and baby.</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-header-orange">Recommended Postnatal Visits</div>', unsafe_allow_html=True)
        pnc_df = pd.DataFrame({
            "Visit": ["PNC 1", "PNC 2", "PNC 3"],
            "When": ["Within 48 hours", "Day 3–7", "Day 42"],
            "Purpose": [
                "Mother and newborn examination",
                "Breastfeeding support and healing check",
                "Full postnatal review and recovery assessment"
            ]
        })
        st.dataframe(pnc_df, use_container_width=True, hide_index=True)

elif page == "🧠 PPD Screening":
    st.markdown('<div class="section-header">Postpartum Depression Screening</div>', unsafe_allow_html=True)
    user = st.session_state["user_data"]
    if not user:
        st.markdown('<div class="alert-warning">Please register or load a beneficiary first.</div>', unsafe_allow_html=True)
    else:
        if user["stage_mode"] != "Post-Delivery":
            st.markdown('<div class="alert-warning">PPD screening is mainly recommended for post-delivery beneficiaries, but you may still use it for demonstration.</div>', unsafe_allow_html=True)

        st.markdown(f'<div class="gov-card"><b>Beneficiary:</b> {user["name"]} | <b>Stage:</b> {user["stage_mode"]}</div>', unsafe_allow_html=True)

        questions = [
            ("I have been able to laugh and see the funny side of things", ["As much as I always could (0)","Not quite so much now (1)","Definitely not so much now (2)","Not at all (3)"]),
            ("I have looked forward with enjoyment to things", ["As much as I ever did (0)","Rather less than I used to (1)","Definitely less than I used to (2)","Hardly at all (3)"]),
            ("I have blamed myself unnecessarily when things went wrong", ["No, never (0)","Not very often (1)","Yes, some of the time (2)","Yes, most of the time (3)"]),
            ("I have been anxious or worried for no good reason", ["No, not at all (0)","Hardly ever (1)","Yes, sometimes (2)","Yes, very often (3)"]),
            ("I have felt scared or panicky for no good reason", ["No, not at all (0)","No, not much (1)","Yes, sometimes (2)","Yes, quite a lot (3)"]),
            ("Things have been getting too much for me", ["No, coping well (0)","Mostly coping (1)","Sometimes not coping (2)","Most of the time not coping (3)"]),
            ("I have been so unhappy that I have had difficulty sleeping", ["No, not at all (0)","Not very often (1)","Yes, sometimes (2)","Yes, most of the time (3)"]),
            ("I have felt sad or miserable", ["No, not at all (0)","Not very often (1)","Yes, quite often (2)","Yes, most of the time (3)"]),
            ("I have been so unhappy that I have been crying", ["No, never (0)","Only occasionally (1)","Yes, quite often (2)","Yes, most of the time (3)"]),
            ("The thought of harming myself has occurred to me", ["Never (0)","Hardly ever (1)","Sometimes (2)","Yes, quite often (3)"])
        ]

        responses = []
        for i, (q, opts) in enumerate(questions, start=1):
            responses.append(st.radio(f"{i}. {q}", opts, key=f"ppd_{i}_{st.session_state['user_id']}"))

        if st.button("Calculate PPD Score"):
            scores = [int(r.split("(")[1].replace(")", "")) for r in responses]
            total = sum(scores)

            if total <= 8:
                level = "LOW RISK"
                box = "alert-success"
            elif total <= 12:
                level = "MODERATE RISK"
                box = "alert-warning"
            else:
                level = "HIGH RISK"
                box = "alert-danger"

            save_ppd_log(st.session_state["user_id"], total, level)
            st.markdown(f'<div class="{box}"><b>EPDS Score: {total}/30 — {level}</b></div>', unsafe_allow_html=True)

elif page == "📊 Dashboard":
    st.markdown('<div class="section-header">Administrative Dashboard & Analytics</div>', unsafe_allow_html=True)
    users_df = get_users_df()
    total_users, total_logs, high_risk = get_counts()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-card"><h3>{total_users}</h3><div>Total Beneficiaries</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><h3>{total_logs}</h3><div>Health Logs</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><h3>{high_risk}</h3><div>High Risk Cases</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card"><h3>{users_df["state"].nunique() if not users_df.empty else 0}</h3><div>States Covered</div></div>', unsafe_allow_html=True)

    if not users_df.empty:
        st.dataframe(users_df, use_container_width=True, hide_index=True)

st.markdown("""
<div class="gov-footer">
    <div><b>National Maternal Health Mission Portal</b> • Ministry of Health & Family Welfare</div>
    <div>Government of India • Digital Health Initiative • © 2025</div>
    <div class="footer-subtext">This is a demonstration prototype for educational and rural health innovation use.</div>
</div>
""", unsafe_allow_html=True)