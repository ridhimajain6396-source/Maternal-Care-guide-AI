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
import streamlit.components.v1 as components

st.set_page_config(page_title="MaternalCare India", page_icon="🏥", layout="wide")
DB_NAME = "maternal_health_portal.db"

# ═══════════════════════════════════════
# LANGUAGE
# ═══════════════════════════════════════
if "lang" not in st.session_state:
    st.session_state["lang"] = "en"
L = st.session_state["lang"]

def T(en, hi):
    return hi if st.session_state["lang"] == "hi" else en

# ═══════════════════════════════════════
# PAGE DEFINITIONS (Key + Labels)
# ═══════════════════════════════════════
PAGES = [
    ("home",          "🏠 Home",                "🏠 होम"),
    ("register",      "📝 Register Beneficiary", "📝 लाभार्थी पंजीकरण"),
    ("journey",       "🤰 Maternal Journey",     "🤰 मातृ यात्रा"),
    ("baby_dev",      "🌱 Baby Development",     "🌱 शिशु विकास"),
    ("health",        "💓 Health Tracker",        "💓 स्वास्थ्य ट्रैकर"),
    ("medicine",      "💊 Medicine Tracker",      "💊 दवाई ट्रैकर"),
    ("nutrition",     "🥗 Nutrition Guide",       "🥗 पोषण मार्गदर्शिका"),
    ("yoga",          "🧘 Yoga & Wellness",       "🧘 योग और कल्याण"),
    ("risk",          "🤖 Risk Assessment",       "🤖 जोखिम मूल्यांकन"),
    ("checkup",       "📅 Checkup Schedule",      "📅 जाँच अनुसूची"),
    ("govt",          "🏛️ Government Benefits",   "🏛️ सरकारी योजनाएँ"),
    ("postdelivery",  "👶 Post-Delivery Care",    "👶 प्रसव बाद देखभाल"),
    ("ppd",           "🧠 PPD Screening",         "🧠 प्रसवोत्तर अवसाद जाँच"),
    ("kick",          "👣 Kick Counter",           "👣 किक काउंटर"),
    ("emergency",     "🆘 Emergency Guide",       "🆘 आपातकालीन मार्गदर्शिका"),
    ("dashboard",     "📊 Dashboard",             "📊 डैशबोर्ड"),
    ("about",         "ℹ️ About Project",          "ℹ️ परियोजना के बारे में"),
]

# ═══════════════════════════════════════
# BABY DEVELOPMENT DATA (Week 1-40)
# ═══════════════════════════════════════
BABY_WEEKS = {
    1: {"emoji":"🔸","size":"Poppy Seed / खसखस","wt":"-","ln":"-",
        "dev":"Fertilization happens. The fertilized egg travels toward the uterus, dividing rapidly into a ball of cells.",
        "dev_hi":"निषेचन होता है। निषेचित अंडा गर्भाशय की ओर बढ़ता है, तेजी से कोशिकाओं में विभाजित होता है।",
        "mom":"No noticeable changes yet. Body prepares uterine lining.",
        "mom_hi":"अभी कोई ध्यान देने योग्य बदलाव नहीं। शरीर गर्भाशय की परत तैयार करता है।",
        "tip":"Start folic acid 400mcg daily. Avoid alcohol & smoking.",
        "tip_hi":"फोलिक एसिड 400mcg रोज शुरू करें। शराब और धूम्रपान से बचें।"},
    2: {"emoji":"🔸","size":"Poppy Seed / खसखस","wt":"-","ln":"-",
        "dev":"Blastocyst implants into uterine wall. Placenta begins forming.",
        "dev_hi":"ब्लास्टोसिस्ट गर्भाशय की दीवार में प्रत्यारोपित होता है। प्लेसेंटा बनना शुरू होता है।",
        "mom":"Light spotting possible (implantation bleeding).",
        "mom_hi":"हल्का स्पॉटिंग संभव (प्रत्या��ोपण रक्तस्राव)।",
        "tip":"Continue folic acid. Stay hydrated.",
        "tip_hi":"फोलिक एसिड जारी रखें। पानी पीती रहें।"},
    3: {"emoji":"🔹","size":"Sesame Seed / तिल","wt":"-","ln":"0.1 mm",
        "dev":"Neural tube forming (future brain & spinal cord). Heart cells begin to develop.",
        "dev_hi":"न्यूरल ट्यूब बनना शुरू (भविष्य का मस्तिष्क और रीढ़)। हृदय कोशिकाएँ विकसित होती हैं।",
        "mom":"Mild fatigue and breast tenderness may begin.",
        "mom_hi":"हल्की थकान और स्तनों में कसाव शुरू हो सकता है।",
        "tip":"Take pregnancy test if period is missed.",
        "tip_hi":"पीरियड मिस होने पर प्रेगनेंसी टेस्ट करें।"},
    4: {"emoji":"🟡","size":"Mustard Seed / राई","wt":"<1g","ln":"2 mm",
        "dev":"Heart starts beating! Three cell layers form different body systems. Tiny limb buds appear.",
        "dev_hi":"दिल धड़कना शुरू! तीन कोशिका परतें विभिन्न शारीरिक प्रणालियाँ बनाती हैं। छोटे अंग कलियाँ दिखती हैं।",
        "mom":"Morning sickness may begin. Fatigue and mood swings common.",
        "mom_hi":"मॉर्निंग सिकनेस शुरू हो सकती है। थकान और मूड स्विंग्स सामान्य।",
        "tip":"Schedule first prenatal visit. Eat small frequent meals.",
        "tip_hi":"पहली प्रसव पूर्व जाँच का समय तय करें। थोड़ा-थोड़ा बार-बार खाएँ।"},
    5: {"emoji":"🍎","size":"Apple Seed / सेब का बीज","wt":"<1g","ln":"3 mm",
        "dev":"Heart beating regularly. Arm & leg buds visible. Brain growing rapidly at 100 new cells per minute.",
        "dev_hi":"दिल नियमित धड़क रहा है। हाथ-पैर की कलियाँ दिखती हैं। मस्तिष्क प्रति मिनट 100 नई कोशिकाएँ बना रहा है।",
        "mom":"Nausea may intensify. Frequent urination begins.",
        "mom_hi":"मतली बढ़ सकती है। बार-बार पेशाब आना शुरू।",
        "tip":"Avoid heavy lifting. Ginger tea helps with nausea.",
        "tip_hi":"भारी सामान न उठाएँ। अदरक की चाय मतली में मदद करती है।"},
    6: {"emoji":"🫛","size":"Sweet Pea / मटर","wt":"<1g","ln":"6 mm",
        "dev":"Facial features forming — nostrils, mouth, ears. Heart beats 150 times per minute!",
        "dev_hi":"चेहरे की विशेषताएँ बनती हैं — नथुने, मुँह, कान। दिल 150 बार/मिनट धड़कता है!",
        "mom":"Increased fatigue. Mood swings. Uterus expanding causes mild cramping.",
        "mom_hi":"बढ़ी थकान। मूड बदलाव। गर्भाशय फैलने से हल्की ऐंठन।",
        "tip":"Light walks are beneficial. Avoid raw or undercooked food.",
        "tip_hi":"हल्की सैर फायदेमंद है। कच्चा या अधपका खाना न खाएँ।"},
    7: {"emoji":"🫐","size":"Blueberry / ब्लूबेरी","wt":"<1g","ln":"1 cm",
        "dev":"Fingers begin forming. Brain generates 100+ new cells per minute. Arms and legs growing.",
        "dev_hi":"उँगलियाँ बनना शुरू। मस्तिष्क 100+ नई कोशिकाएँ/मिनट। हाथ-पैर बढ़ रहे हैं।",
        "mom":"Nausea peaks. Food cravings and aversions are strong.",
        "mom_hi":"मतली चरम पर। खाने की इच्छा या अरुचि तेज।",
        "tip":"Eat what you can tolerate. Ask doctor about Vitamin B6.",
        "tip_hi":"जो खा सकें वो खाएँ। डॉक्टर से B6 के बारे में पूछें।"},
    8: {"emoji":"🍇","size":"Raspberry / रसभरी","wt":"1g","ln":"1.6 cm",
        "dev":"Baby can move (you can't feel yet). Fingers, toes, and eyes developing. All major organs forming.",
        "dev_hi":"शिशु हिल सकता है (आप अभी महसूस नहीं करेंगी)। उँगलियाँ, पैर, आँखें विकसित। सभी प्रमुख अंग बन रहे।",
        "mom":"Uterus expanding. Bloating common. First ultrasound usually now.",
        "mom_hi":"गर्भाशय फैल रहा है। पेट फूलना सामान्य। पहला अल्ट्रासाउंड अब होता है।",
        "tip":"First ultrasound time! Stay positive and take prenatal vitamins.",
        "tip_hi":"पहला अल्ट्रासाउंड! सकारात्मक रहें और प्रसव पूर्व विटामिन लें।"},
    10: {"emoji":"🍊","size":"Kumquat / छोटा संतरा","wt":"4g","ln":"3 cm",
        "dev":"Bones and cartilage forming. Baby can swallow and kick. All vital organs functioning.",
        "dev_hi":"हड्डियाँ और उपास्थि बन रही हैं। शिशु निगल और लात मार सकता है।",
        "mom":"Morning sickness may reduce. Veins more visible on skin.",
        "mom_hi":"मॉर्निंग सिकनेस कम हो सकती है। नसें अधिक दिखती हैं।",
        "tip":"Continue prenatal vitamins. Start thinking about birth plan.",
        "tip_hi":"प्रसव पूर्व विटामिन जारी रखें। जन्म योजना के बारे में सोचें।"},
    12: {"emoji":"🍋","size":"Lime / नींबू","wt":"14g","ln":"5.4 cm",
        "dev":"All essential organs formed! Baby opens/closes fingers. Reflexes developing. End of embryonic period.",
        "dev_hi":"सभी अंग बन चुके! उँगलियाँ खोल-बंद कर सकता है। सजगता विकसित। भ्रूण काल समाप्त।",
        "mom":"End of first trimester! Nausea usually reduces. Miscarriage risk drops significantly.",
        "mom_hi":"पहली तिमाही समाप्त! मतली कम। गर्भपात जोखिम काफी कम।",
        "tip":"🎉 Trimester 1 complete! Share news with family if you wish.",
        "tip_hi":"🎉 पहली तिमाही पूरी! चाहें तो परिवार को खुशखबरी दें।"},
    14: {"emoji":"🍑","size":"Peach / आड़ू","wt":"43g","ln":"8.5 cm",
        "dev":"Second trimester! Baby has unique fingerprints. Facial muscles working — can squint and frown.",
        "dev_hi":"दूसरी तिमाही! अद्वितीय फिंगरप्रिंट। चेहरे की मांसपेशियाँ काम करतीं — भौंह सिकोड़ सकता है।",
        "mom":"Energy returns! 'Pregnancy glow' may appear. Appetite increases.",
        "mom_hi":"ऊर्जा लौटती है! 'प्रेगनेंसी ग्लो' दिख सकता है। भूख बढ़ती है।",
        "tip":"Good time to start moderate exercise. Eat calcium-rich foods.",
        "tip_hi":"मध्यम व्यायाम शुरू करने का अच्छा समय। कैल्शियम युक्त भोजन खाएँ।"},
    16: {"emoji":"🥑","size":"Avocado / एवोकैडो","wt":"100g","ln":"11.5 cm",
        "dev":"Baby makes facial expressions! Skeleton hardening. Can hear your voice and music!",
        "dev_hi":"शिशु चेहरे के भाव बनाता है! कंकाल कठोर हो रहा। आपकी आवाज़ और संगीत सुन सकता है!",
        "mom":"You may feel first flutters (quickening)! Baby bump becoming visible.",
        "mom_hi":"पहली हलचल (क्विकनिंग) महसूस हो सकती है! बेबी बंप दिखने लगता है।",
        "tip":"Talk and sing to baby — they hear you! Schedule anomaly scan.",
        "tip_hi":"शिशु से बात करें, गाएँ — वे सुन सकते हैं! एनॉमली स्कैन का समय तय करें।"},
    20: {"emoji":"🍌","size":"Banana / केला","wt":"300g","ln":"25 cm",
        "dev":"Halfway! Baby swallows, tastes, and has sleep-wake cycle. Hair growing on head. Vernix coating forms.",
        "dev_hi":"आधा रास्ता! निगल सकता है, स्वाद ले सकता है, सोने-जागने का चक्र। सिर पर बाल। वर्निक्स परत बनती है।",
        "mom":"Belly clearly visible. Regular movements felt. Back pain may increase.",
        "mom_hi":"पेट स्पष्ट दिखता है। नियमित हलचल महसूस। पीठ दर्द बढ़ सकता है।",
        "tip":"Get anomaly scan (level 2 ultrasound). Sleep on left side.",
        "tip_hi":"एनॉमली स्कैन कराएँ। बाईं करवट सोएँ।"},
    24: {"emoji":"🌽","size":"Corn Cob / मक्के का भुट्टा","wt":"600g","ln":"30 cm",
        "dev":"Lungs developing surfactant. Responds to sound and light. Taste buds fully formed. Can hiccup!",
        "dev_hi":"फेफड़ों में सर्फैक्टेंट विकसित। ध्वनि-प्रकाश पर प्रतिक्रिया। स्वाद कलिकाएँ पूर्ण। हिचकी ले सकता है!",
        "mom":"Glucose test recommended. Stretch marks may appear. Braxton Hicks possible.",
        "mom_hi":"ग्लूकोज़ टेस्ट की सलाह। स्ट्रेच मार्क्स दिख सकते हैं। ब्रेक्सटन हिक्स संभव।",
        "tip":"Get gestational diabetes test. Practice breathing exercises.",
        "tip_hi":"गर्भकालीन मधुमेह जाँच कराएँ। साँस के व्यायाम करें।"},
    28: {"emoji":"🍆","size":"Eggplant / बैंगन","wt":"1 kg","ln":"37 cm",
        "dev":"Third trimester! Baby opens eyes, dreams during REM sleep, recognizes your voice. Brain developing rapidly.",
        "dev_hi":"तीसरी तिमाही! आँखें खोलता है, REM नींद में सपने देखता है, आपकी आवाज़ पहचानता है। मस्तिष्क तेजी से विकसित।",
        "mom":"Shortness of breath. Frequent urination returns. Leg cramps possible.",
        "mom_hi":"साँस फूलना। बार-बार पेशाब लौटता है। पैर में ऐंठन संभव।",
        "tip":"Start counting kicks (10 movements in 2 hours). Begin third trimester check-ups.",
        "tip_hi":"किक गिनना शुरू करें (2 घंटे में 10)। तीसरी तिमाही जाँच शुरू करें।"},
    32: {"emoji":"🎃","size":"Squash / कद्दू","wt":"1.7 kg","ln":"42 cm",
        "dev":"Practicing breathing movements. Fat layers building. Bones fully developed but still soft. Lungs maturing.",
        "dev_hi":"साँस लेने का अभ्यास। वसा परतें बन रही हैं। हड्डियाँ विकसित पर नरम। फेफड़े परिपक्व हो रहे।",
        "mom":"Difficulty sleeping. Heartburn increases. Baby usually head-down now.",
        "mom_hi":"सोने में कठिनाई। एसिडिटी बढ़ती है। शिशु आमतौर पर सिर नीचे।",
        "tip":"Pack hospital bag. Learn labor signs. Practice labor breathing.",
        "tip_hi":"अस्पताल बैग तैयार करें। प्रसव संकेत जानें। प्रसव साँस अभ्यास।"},
    36: {"emoji":"🍈","size":"Honeydew Melon / खरबूज़ा","wt":"2.6 kg","ln":"47 cm",
        "dev":"Lungs nearly mature. Immune system strengthening. Gaining ~30g per day. Most organs ready.",
        "dev_hi":"फेफड़े लगभग परिपक्व। प्रतिरक्षा मजबूत। रोज ~30g वज़न बढ़ रहा। अधिकांश अंग तैयार।",
        "mom":"Baby may drop into pelvis. Breathing easier but pelvic pressure increases.",
        "mom_hi":"शिशु श्रोणि में उतर सकता है। साँस आसान पर श्रोणि दबाव बढ़ता है।",
        "tip":"Weekly check-ups now. Hospital bag ready. Know hospital route.",
        "tip_hi":"अब साप्ताहिक जाँच। बैग तैयार। अस्पताल का रास्ता जानें।"},
    38: {"emoji":"🎃","size":"Pumpkin / कद्दू","wt":"3.1 kg","ln":"49 cm",
        "dev":"Final weight gain. Brain and lungs still maturing. Lanugo (body hair) shedding. Meconium forming.",
        "dev_hi":"अंतिम वज़न बढ़ाव। मस्तिष्क-फेफड़े परिपक्व हो रहे। लैनुगो झड़ रहा। मेकोनियम बन रहा।",
        "mom":"Intense pelvic pressure. Mucus plug may release. Watch for labor signs.",
        "mom_hi":"तीव्र श्रोणि दबाव। म्यूकस प्लग निकल सकता है। प्रसव संकेत देखें।",
        "tip":"Rest as much as possible. Eat energy foods. Stay near hospital.",
        "tip_hi":"जितना हो सके आराम। ऊर्जा भोजन खाएँ। अस्पताल के पास रहें।"},
    40: {"emoji":"🍉","size":"Watermelon / तरबूज़","wt":"3.4 kg","ln":"51 cm",
        "dev":"Due date! Baby is READY! All organs fully mature. Head engaged in pelvis. Ready to breathe independently!",
        "dev_hi":"ड्यू डेट! शिशु तैयार! सभी अंग पूर्ण परिपक्व। सिर श्रोणि में। स्वतंत्र साँस के लिए तैयार!",
        "mom":"Contractions may begin any time. Nesting instinct. Doctor may discuss induction.",
        "mom_hi":"संकुचन कभी भी शुरू हो सकते हैं। नेस्टिंग प्रवृत्ति। डॉक्टर इंडक्शन पर चर्चा कर सकते हैं।",
        "tip":"🎉 Your baby is ready! Trust your body. You did an amazing job!",
        "tip_hi":"🎉 शिशु तैयार है! अपने शरीर पर भरोसा रखें। आपने अद्भुत काम किया है!"},
}

# ═══════════════════════════════════════
# CSS
# ═══════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'Noto Sans','Segoe UI',sans-serif;}
.stApp {background:#f0f4f8;color:#1d2939;}
.tricolor-bar {display:flex;height:6px;width:100%;margin-bottom:0;}
.tricolor-bar .orange{flex:1;background:#FF9933;} .tricolor-bar .white{flex:1;background:#FFF;} .tricolor-bar .green{flex:1;background:#138808;}
.gov-header{background:linear-gradient(135deg,#0b2545,#13315c,#0b2545);padding:20px 28px;border-radius:0 0 16px 16px;margin-bottom:16px;box-shadow:0 6px 20px rgba(11,37,69,.25);position:relative;overflow:hidden;}
.gov-header::before{content:'';position:absolute;top:0;left:0;right:0;height:4px;background:linear-gradient(90deg,#FF9933,#FFF,#138808);}
.gov-header-flex{display:flex;align-items:center;gap:18px;flex-wrap:wrap;}
.gov-emblem{font-size:44px;line-height:1;}
.gov-header-title{font-size:26px;font-weight:800;color:#fff;margin-bottom:2px;}
.gov-header-subtitle{font-size:13px;color:#b0c4de;}
.gov-header-ministry{font-size:11px;color:#7a9cc6;margin-top:4px;}
.gov-header-badge{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);border-radius:10px;padding:8px 14px;text-align:center;color:#fff;margin-left:auto;}
.hero-banner{background:linear-gradient(135deg,#1a4b8c,#2563eb,#1e40af);border-radius:16px;padding:32px 28px;margin-bottom:18px;color:#fff;box-shadow:0 6px 24px rgba(30,64,175,.2);}
.hero-title{font-size:28px;font-weight:800;margin-bottom:6px;}
.hero-subtitle{font-size:15px;color:#bfdbfe;max-width:700px;}
.hero-stats{display:flex;gap:20px;margin-top:18px;flex-wrap:wrap;}
.hero-stat{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);border-radius:12px;padding:10px 18px;text-align:center;}
.hero-stat-num{font-size:24px;font-weight:800;color:#FF9933;}
.hero-stat-label{font-size:11px;color:#bfdbfe;}
.section-header{background:linear-gradient(90deg,#e8f1ff,#fff);border-left:6px solid #0b5cab;border-radius:0 10px 10px 0;padding:12px 18px;margin:16px 0;font-weight:700;font-size:18px;color:#0b3b78;}
.section-header-orange{background:linear-gradient(90deg,#fff8f0,#fff);border-left:6px solid #FF9933;border-radius:0 10px 10px 0;padding:12px 18px;margin:16px 0;font-weight:700;font-size:18px;color:#7c4a00;}
.gov-card{background:#fff;border:1px solid #d7deea;border-radius:14px;padding:18px;box-shadow:0 4px 14px rgba(16,24,40,.05);margin-bottom:14px;}
.metric-card{background:#fff;border:1px solid #d7deea;border-radius:14px;padding:16px;text-align:center;box-shadow:0 3px 12px rgba(16,24,40,.05);}
.metric-card h3{font-size:28px;font-weight:800;color:#0b5cab;margin:0;}
.metric-card div{font-size:12px;color:#667085;margin-top:4px;}
.feature-card{background:#fff;border:1px solid #d7deea;border-radius:14px;padding:20px;text-align:center;box-shadow:0 3px 14px rgba(16,24,40,.06);margin-bottom:14px;transition:transform .2s;}
.feature-card:hover{transform:translateY(-4px);box-shadow:0 8px 24px rgba(16,24,40,.12);}
.feature-card .icon{font-size:36px;margin-bottom:8px;}
.feature-card h4{color:#0b3b78;margin:6px 0;font-size:16px;}
.feature-card p{color:#667085;font-size:13px;margin:0;}
.scheme-card{background:linear-gradient(135deg,#fffdf7,#fff9eb);border:1px solid #f5d08a;border-left:6px solid #c98a00;border-radius:14px;padding:18px;margin-bottom:14px;}
.scheme-card h4{color:#7c4a00;margin-bottom:8px;}
.scheme-card .amount{display:inline-block;background:#FF9933;color:#fff;padding:3px 12px;border-radius:20px;font-weight:700;font-size:13px;margin-bottom:8px;}
.alert-danger{background:#fff4f2;border:1px solid #f2b8b5;border-left:6px solid #d92d20;border-radius:12px;padding:14px 18px;margin-bottom:12px;}
.alert-warning{background:#fffcf0;border:1px solid #fde68a;border-left:6px solid #f59e0b;border-radius:12px;padding:14px 18px;margin-bottom:12px;}
.alert-success{background:#ecfdf3;border:1px solid #abefc6;border-left:6px solid #12b76a;border-radius:12px;padding:14px 18px;margin-bottom:12px;}
.alert-info{background:#eff8ff;border:1px solid #b2ddff;border-left:6px solid #2e90fa;border-radius:12px;padding:14px 18px;margin-bottom:12px;}
div.stButton>button,div.stFormSubmitButton>button{background:linear-gradient(90deg,#0b5cab,#2563eb);color:#fff;border:none;border-radius:10px;padding:.6rem 1.4rem;font-weight:700;}
div.stButton>button:hover{background:linear-gradient(90deg,#084a8d,#1d4ed8);}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0b2545,#0f3460);border-right:2px solid #1a3a6b;}
[data-testid="stSidebar"] .stMarkdown,[data-testid="stSidebar"] .stMarkdown p,[data-testid="stSidebar"] .stMarkdown div,[data-testid="stSidebar"] .stMarkdown span,[data-testid="stSidebar"] .stCaption,[data-testid="stSidebar"] .stAlert,[data-testid="stSidebar"] .stAlert p{color:#f8fafc!important;}
[data-testid="stSidebar"] .stRadio label,[data-testid="stSidebar"] .stRadio label span,[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label,[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label span{color:#fff!important;opacity:1!important;font-weight:600!important;}
[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.15)!important;}
[data-testid="stSidebar"] .stSelectbox label,[data-testid="stSidebar"] .stTextInput label{color:#fff!important;font-weight:600!important;}
.stTextInput label,.stNumberInput label,.stDateInput label,.stSelectbox label,.stTextArea label,.stMultiSelect label,.stSlider label{color:#0b2545!important;font-weight:700!important;font-size:14px!important;opacity:1!important;}
div[data-testid="stAppViewContainer"] .stRadio>label{color:#0b2545!important;font-weight:700!important;}
div[data-testid="stAppViewContainer"] .stRadio div[role="radiogroup"] label,div[data-testid="stAppViewContainer"] .stRadio div[role="radiogroup"] label span,div[data-testid="stAppViewContainer"] .stRadio div[role="radiogroup"] p{color:#0b2545!important;opacity:1!important;}
.gov-footer{background:#0b2545;color:#f8fafc;padding:24px 28px;border-radius:16px 16px 0 0;margin-top:30px;text-align:center;font-size:13px;line-height:1.8;border-top:4px solid #FF9933;}
.gov-footer div{color:#f8fafc!important;}
.gov-footer .footer-subtext{color:#cbd5e1!important;font-size:12px;}
.video-card{background:#fff;border:1px solid #d7deea;border-radius:14px;padding:14px;box-shadow:0 3px 12px rgba(16,24,40,.05);margin-bottom:14px;}
.video-card h4{color:#0b3b78;margin:8px 0 4px;font-size:15px;} .video-card p{color:#667085;font-size:13px;margin:0 0 8px;}
.team-card{background:#fff;border:1px solid #d7deea;border-radius:14px;padding:18px;text-align:center;box-shadow:0 3px 12px rgba(16,24,40,.05);margin-bottom:14px;}
.team-card .emoji{font-size:40px;margin-bottom:6px;} .team-card h4{color:#0b3b78;margin:4px 0;} .team-card .role{color:#2563eb;font-size:12px;font-weight:700;} .team-card p{color:#667085;font-size:12px;margin:0;}
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════
# HEADER
# ═══════════════════════════════════════
st.markdown(f"""
<div class="tricolor-bar"><div class="orange"></div><div class="white"></div><div class="green"></div></div>
<div class="gov-header"><div class="gov-header-flex">
<div class="gov-emblem">🏥</div><div>
<div class="gov-header-title">{T("MaternalCare India","मातृ-���ेखभाल भारत")}</div>
<div class="gov-header-subtitle">{T("AI-Powered Maternal Health & Wellness Platform","AI-संचालित मातृ स्वास्थ्य एवं कल्याण मंच")}</div>
<div class="gov-header-ministry">{T("Ministry of Health & Family Welfare • Government of India","स्वास्थ्य एवं परिवार कल्याण मंत्रालय • भारत सरकार")}</div>
</div><div class="gov-header-badge"><div style="font-size:22px;font-weight:800;color:#FF9933;">🇮🇳</div><div style="font-size:10px;color:#b0c4de;">{T("Service & Safety","सेवा और सुरक्षा")}</div></div>
</div></div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════
# DATABASE
# ═══════════════════════════════════════
def get_conn():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_conn(); c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,age INTEGER,phone TEXT,email TEXT,village TEXT,district TEXT,state TEXT,lmp_date TEXT,pregnancy_confirm_date TEXT,edd_date TEXT,current_week INTEGER,trimester TEXT,stage_mode TEXT,weight REAL,height REAL,bmi REAL,blood_group TEXT,previous_pregnancies INTEGER,previous_complications TEXT,delivery_date TEXT,registered_on TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS health_logs (id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,log_date TEXT,weight REAL,bp_systolic INTEGER,bp_diastolic INTEGER,hemoglobin REAL,blood_sugar REAL,temperature REAL,symptoms TEXT,water_intake INTEGER,sleep_hours INTEGER,mood TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS medicine_logs (id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,log_date TEXT,medicines_taken TEXT,compliance_percent REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS nutrition_logs (id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,log_date TEXT,breakfast TEXT,lunch TEXT,snack TEXT,dinner TEXT,diet_score INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS risk_logs (id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,assessed_on TEXT,risk_level TEXT,probability_low REAL,probability_medium REAL,probability_high REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS ppd_logs (id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,screened_on TEXT,total_score INTEGER,risk_level TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS kick_logs (id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,log_date TEXT,log_time TEXT,kick_count INTEGER,duration_minutes INTEGER)")
    conn.commit(); conn.close()

init_db()

# ═══════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════
def calc_pregnancy(lmp_date):
    days = (date.today() - lmp_date).days; week = max(0, days // 7); edd = lmp_date + timedelta(days=280)
    tri = "First Trimester" if week <= 12 else "Second Trimester" if week <= 26 else "Third Trimester"
    return week, edd, tri

def calc_bmi(w, h_cm):
    h = h_cm / 100; return round(w / (h * h), 1) if h > 0 else 0

def save_user(d):
    conn = get_conn(); c = conn.cursor()
    c.execute("INSERT INTO users (name,age,phone,email,village,district,state,lmp_date,pregnancy_confirm_date,edd_date,current_week,trimester,stage_mode,weight,height,bmi,blood_group,previous_pregnancies,previous_complications,delivery_date,registered_on) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (d["name"],d["age"],d["phone"],d["email"],d["village"],d["district"],d["state"],d["lmp_date"],d["pregnancy_confirm_date"],d["edd_date"],d["current_week"],d["trimester"],d["stage_mode"],d["weight"],d["height"],d["bmi"],d["blood_group"],d["previous_pregnancies"],d["previous_complications"],d["delivery_date"],datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit(); uid = c.lastrowid; conn.close(); return uid

def save_health_log(uid, l):
    conn = get_conn(); c = conn.cursor()
    c.execute("INSERT INTO health_logs (user_id,log_date,weight,bp_systolic,bp_diastolic,hemoglobin,blood_sugar,temperature,symptoms,water_intake,sleep_hours,mood) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        (uid,date.today().strftime("%Y-%m-%d"),l["weight"],l["bp_systolic"],l["bp_diastolic"],l["hemoglobin"],l["blood_sugar"],l["temperature"],", ".join(l["symptoms"]),l["water_intake"],l["sleep_hours"],l["mood"]))
    conn.commit(); conn.close()

def save_medicine_log(uid, meds, comp):
    conn = get_conn(); c = conn.cursor()
    c.execute("INSERT INTO medicine_logs (user_id,log_date,medicines_taken,compliance_percent) VALUES (?,?,?,?)",(uid,date.today().strftime("%Y-%m-%d"),", ".join(meds),comp))
    conn.commit(); conn.close()

def save_nutrition_log(uid, b, lu, s, d, score):
    conn = get_conn(); c = conn.cursor()
    c.execute("INSERT INTO nutrition_logs (user_id,log_date,breakfast,lunch,snack,dinner,diet_score) VALUES (?,?,?,?,?,?,?)",(uid,date.today().strftime("%Y-%m-%d"),", ".join(b),", ".join(lu),", ".join(s),", ".join(d),score))
    conn.commit(); conn.close()

def save_risk_log(uid, level, p0, p1, p2):
    conn = get_conn(); c = conn.cursor()
    c.execute("INSERT INTO risk_logs (user_id,assessed_on,risk_level,probability_low,probability_medium,probability_high) VALUES (?,?,?,?,?,?)",(uid,date.today().strftime("%Y-%m-%d"),level,p0,p1,p2))
    conn.commit(); conn.close()

def save_ppd_log(uid, score, level):
    conn = get_conn(); c = conn.cursor()
    c.execute("INSERT INTO ppd_logs (user_id,screened_on,total_score,risk_level) VALUES (?,?,?,?)",(uid,date.today().strftime("%Y-%m-%d"),score,level))
    conn.commit(); conn.close()

def save_kick_log(uid, count, dur):
    conn = get_conn(); c = conn.cursor(); now = datetime.now()
    c.execute("INSERT INTO kick_logs (user_id,log_date,log_time,kick_count,duration_minutes) VALUES (?,?,?,?,?)",(uid,now.strftime("%Y-%m-%d"),now.strftime("%H:%M:%S"),count,dur))
    conn.commit(); conn.close()

def get_counts():
    conn = get_conn(); c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users"); u = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM health_logs"); l = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM risk_logs WHERE risk_level='HIGH RISK'"); h = c.fetchone()[0]
    conn.close(); return u, l, h

def get_users_df():
    conn = get_conn(); df = pd.read_sql_query("SELECT * FROM users", conn); conn.close(); return df

def get_all_users():
    conn = get_conn(); c = conn.cursor()
    c.execute("SELECT id,name,phone,district,state FROM users ORDER BY id DESC")
    u = c.fetchall(); conn.close(); return u

def get_user_by_id(uid):
    conn = get_conn(); c = conn.cursor(); c.execute("SELECT * FROM users WHERE id=?",(uid,)); u = c.fetchone(); conn.close(); return u

def get_user_by_phone(ph):
    conn = get_conn(); c = conn.cursor(); c.execute("SELECT * FROM users WHERE phone=?",(ph,)); u = c.fetchone(); conn.close(); return u

def set_active_user(row):
    if not row: return
    st.session_state["user_id"] = row[0]
    st.session_state["user_data"] = {"name":row[1],"age":row[2],"phone":row[3],"email":row[4],"village":row[5],"district":row[6],"state":row[7],"lmp_date":row[8],"pregnancy_confirm_date":row[9],"edd_date":row[10],"current_week":row[11],"trimester":row[12],"stage_mode":row[13],"weight":row[14],"height":row[15],"bmi":row[16],"blood_group":row[17],"previous_pregnancies":row[18],"previous_complications":row[19],"delivery_date":row[20]}

def send_email(to_email, name, week, edd):
    try:
        msg = MIMEText(f"Dear {name},\n\nRegistration confirmed.\nWeek: {week}\nEDD: {edd}\n\nRegards,\nMaternalCare India")
        msg["Subject"] = "Registration Confirmed – MaternalCare India"
        msg["From"] = "maternalcare.guide@gmail.com"
        msg["To"] = to_email
        s = smtplib.SMTP("smtp.gmail.com", 587); s.starttls()
        s.login("maternalcare.guide@gmail.com", "bskujydvmsamuulr")
        s.send_message(msg); s.quit(); return True
    except: return False

def embed_yt(vid_id, h=315):
    components.html(f'<iframe width="100%" height="{h}" src="https://www.youtube.com/embed/{vid_id}" frameborder="0" allowfullscreen></iframe>', height=h+10)

# ═══════════════════════════════════════
# SESSION + ML
# ═══════════════════════════════════════
for k, v in [("user_id",None),("user_data",None),("kick_count",0),("kick_start",None)]:
    if k not in st.session_state: st.session_state[k] = v

@st.cache_resource
def train_model():
    np.random.seed(42); n=1200
    a=np.random.randint(16,45,n);b=np.random.uniform(16,38,n);s1=np.random.randint(85,185,n);d1=np.random.randint(55,120,n)
    hb=np.random.uniform(5,16,n);su=np.random.randint(60,300,n);pr=np.random.choice([0,1],n,p=[.7,.3]);wk=np.random.randint(1,42,n)
    r=[]
    for i in range(n):
        sc=0
        if a[i]<20 or a[i]>35:sc+=2
        if b[i]<18.5 or b[i]>30:sc+=2
        if s1[i]>140:sc+=3
        if d1[i]>90:sc+=2
        if hb[i]<7:sc+=3
        elif hb[i]<11:sc+=1
        if su[i]>200:sc+=3
        elif su[i]>140:sc+=1
        if pr[i]==1:sc+=2
        r.append(2 if sc>=6 else 1 if sc>=3 else 0)
    m=RandomForestClassifier(n_estimators=120,random_state=42,class_weight="balanced")
    m.fit(np.column_stack([a,b,s1,d1,hb,su,pr,wk]),np.array(r));return m
risk_model = train_model()

# ═══════════════════════════════════════
# SIDEBAR  (FIX: index-based nav)
# ═══════════════════════════════════════
st.sidebar.markdown(f"### 🇮🇳 {T('MaternalCare Services','मातृ-देखभाल सेवाएँ')}")
st.sidebar.markdown("---")

lang_choice = st.sidebar.radio("🌐 Language / भाषा", ["English","हिंदी"], index=0 if L=="en" else 1)
if lang_choice=="English" and L!="en": st.session_state["lang"]="en"; st.rerun()
if lang_choice=="हिंदी" and L!="hi": st.session_state["lang"]="hi"; st.rerun()

st.sidebar.markdown("---")

# Build labels from PAGES using current language
nav_labels = [p[2] if L=="hi" else p[1] for p in PAGES]
nav_keys   = [p[0] for p in PAGES]

sel_label = st.sidebar.radio(T("Navigate to:","यहाँ जाएँ:"), nav_labels)
page_key = nav_keys[nav_labels.index(sel_label)]

st.sidebar.markdown("---")
ud = st.session_state["user_data"]
if ud:
    st.sidebar.success(f"👤 {ud['name']}")
    st.sidebar.caption(f"📍 {ud['district']}, {ud['state']}")
    st.sidebar.caption(f"📅 Week {ud.get('current_week','-')} • {ud.get('trimester','-')}")
else:
    st.sidebar.info(T("No beneficiary registered","कोई लाभार्थी पंजीकृत नहीं"))

st.sidebar.markdown("---")
st.sidebar.markdown(f"### {T('Load Beneficiary','लाभार्थी लोड करें')}")
all_users = get_all_users()
if all_users:
    opts = {f"{u[1]} | {u[2]}": u[0] for u in all_users}
    sel = st.sidebar.selectbox(T("Select","चुनें"), ["--"]+list(opts.keys()))
    if sel!="--" and st.sidebar.button("Load"): set_active_user(get_user_by_id(opts[sel])); st.rerun()
    ph = st.sidebar.text_input(T("Search by Phone","फ़ोन से खोजें"))
    if st.sidebar.button("🔍"):
        r = get_user_by_phone(ph.strip())
        if r: set_active_user(r); st.rerun()
        else: st.sidebar.error("Not found")

st.sidebar.markdown("---")
st.sidebar.caption("📞 Helpline: 104 | 🚑 Emergency: 108")

# ═══════════════════════════════════════
# HELPER: check user loaded
# ═══════════════════════════════════════
def need_user():
    if not st.session_state["user_data"]:
        st.markdown(f'<div class="alert-warning">{T("Please register or load a beneficiary first.","कृपया पहले लाभार्थी पंजीकरण करें या लोड करें।")}</div>', unsafe_allow_html=True)
        return True
    return False

def user_card():
    u = st.session_state["user_data"]
    st.markdown(f'<div class="gov-card"><b>{T("Beneficiary","लाभार्थी")}:</b> {u["name"]} | <b>{T("Week","सप्ताह")}:</b> {u["current_week"]} | <b>{T("Stage","स्थिति")}:</b> {u["trimester"]}</div>', unsafe_allow_html=True)

YOGA_VIDEOS = {
    "first":[{"id":"j7rKKpwdXNE","t":"Gentle Prenatal Yoga – First Trimester","d":"25 min"}],
    "second":[{"id":"K-X3fDqBcBg","t":"Prenatal Yoga – Second Trimester","d":"30 min"}],
    "third":[{"id":"CBxYHPMC_os","t":"Third Trimester Yoga","d":"25 min"}],
    "post":[{"id":"GQyU9tBnS3U","t":"Postnatal Yoga Recovery","d":"20 min"}],
}
MED_VIDEOS = [{"id":"QHkXvPq2pQE","t":"Pregnancy Meditation – Calm & Connect","d":"15 min"},{"id":"inpok4MKVLM","t":"Body Scan Meditation","d":"10 min"}]
BREATH_VIDEOS = [{"id":"8VwufJrUhic","t":"Prenatal Breathing for Labor","d":"12 min"}]


# ══════════════════════════════════════════
#            P A G E S
# ══════════════════════════════════════════

# ──────────── HOME ────────────
if page_key == "home":
    users, logs, high = get_counts()
    st.markdown(f"""
    <div class="hero-banner">
        <div class="hero-title">{T("From Pregnancy to Recovery — Powered by AI & Care","गर्भावस्था से रिकवरी तक — AI और देखभाल द्वारा संचालित")}</div>
        <div class="hero-subtitle">{T("Comprehensive maternal health platform with AI risk prediction, yoga & meditation, nutrition, government schemes, and postnatal support.","AI जोखिम भविष्यवाणी, योग, ध्यान, पोषण, सरकारी योजनाएँ और प्रसवोत्तर सहायता के साथ व्यापक मातृ स्वास्थ्य मंच।")}</div>
        <div class="hero-stats">
            <div class="hero-stat"><div class="hero-stat-num">{users}</div><div class="hero-stat-label">{T("Registered Women","पंजीकृत महिलाएँ")}</div></div>
            <div class="hero-stat"><div class="hero-stat-num">{logs}</div><div class="hero-stat-label">{T("Health Logs","स्वास्थ्य रिकॉर्ड")}</div></div>
            <div class="hero-stat"><div class="hero-stat-num">{high}</div><div class="hero-stat-label">{T("High Risk","उच्च जोखिम")}</div></div>
            <div class="hero-stat"><div class="hero-stat-num">5+</div><div class="hero-stat-label">{T("Schemes","योजनाएँ")}</div></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f'<div class="section-header">{T("Platform Features","मंच की विशेषताएँ")}</div>', unsafe_allow_html=True)
    feats = [("🤖",T("AI Risk","AI जोखिम"),T("ML pregnancy risk analysis","ML गर्भावस्था जोखिम विश्लेषण")),
             ("🌱",T("Baby Journey","शिशु यात्रा"),T("Animated week-by-week growth","एनिमेटेड सप्ताह-दर-सप्ताह विकास")),
             ("🧘",T("Yoga & Wellness","योग एवं कल्याण"),T("Videos, breathing, exercises","वीडियो, साँस, व्यायाम")),
             ("💊",T("Medicine","दवाई"),T("Stage-specific compliance","चरण-विशिष्ट अनुपालन")),
             ("🥗",T("Nutrition","पोषण"),T("Diet scoring & analysis","आहार स्कोरिंग और विश्लेषण")),
             ("🏛️",T("Govt Schemes","सरकारी योजनाएँ"),T("JSY, PMMVY, JSSK check","JSY, PMMVY, JSSK जाँच")),
             ("🧠",T("PPD Screening","PPD जाँच"),T("EPDS assessment","EPDS मूल्यांकन")),
             ("📊",T("Dashboard","डैशबोर्ड"),T("Analytics & export","एनालिटिक्स और निर्यात"))]
    cols = st.columns(4)
    for i,(ic,tt,dd) in enumerate(feats):
        with cols[i%4]:
            st.markdown(f'<div class="feature-card"><div class="icon">{ic}</div><h4>{tt}</h4><p>{dd}</p></div>', unsafe_allow_html=True)


# ──────────── REGISTER ────────────
elif page_key == "register":
    st.markdown(f'<div class="section-header">{T("Beneficiary Registration","लाभार्थी पंजीकरण")}</div>', unsafe_allow_html=True)
    with st.form("reg"):
        c1,c2 = st.columns(2)
        with c1:
            st.markdown(f"##### {T('Personal Info','व्यक्तिगत जानकारी')}")
            name=st.text_input(T("Full Name *","पूरा नाम *")); age=st.number_input(T("Age","उम्र"),15,50,24)
            phone=st.text_input(T("Phone *","फ़ोन *"),max_chars=10); email=st.text_input(T("Email *","ईमेल *"))
            village=st.text_input(T("Village","गाँव")); district=st.text_input(T("District","जिला"))
            state=st.selectbox(T("State","राज्य"),["Uttar Pradesh","Bihar","Madhya Pradesh","Rajasthan","Jharkhand","Odisha","Chhattisgarh","Assam","West Bengal","Maharashtra","Other"])
        with c2:
            st.markdown(f"##### {T('Medical Info','चिकित्सा जानकारी')}")
            stage_mode=st.selectbox(T("Stage","स्थिति"),["Pregnancy","Post-Delivery"])
            if stage_mode=="Pregnancy":
                lmp=st.date_input("LMP"); conf=st.date_input(T("Confirmation Date","पुष्टि तिथि")); dd=None; wk,edd,tri=calc_pregnancy(lmp)
            else:
                dd=st.date_input(T("Delivery Date","प्रसव तिथि")); lmp=date.today(); conf=date.today(); wk=0; edd=dd; tri="Post-Delivery"
            ht=st.number_input(T("Height (cm)","ऊँचाई (सेमी)"),120,210,155); wt=st.number_input(T("Weight (kg)","वज़न (किग्रा)"),30.0,160.0,55.0,0.5)
            bg=st.selectbox(T("Blood Group","रक्त समूह"),["A+","A-","B+","B-","O+","O-","AB+","AB-","Don't know"])
            pp=st.number_input(T("Previous Pregnancies","पिछली गर्भावस्थाएँ"),0,10,0)
            pc=st.selectbox(T("Complications","जटिलताएँ"),["No","High BP","Diabetes","Miscarriage","C-Section","Other"])
        bmi=calc_bmi(wt,ht)
        st.markdown(f'<div class="alert-info"><b>BMI:</b> {bmi} | <b>Week:</b> {wk if stage_mode=="Pregnancy" else "Post-Delivery"} | <b>EDD:</b> {edd}</div>', unsafe_allow_html=True)
        sub=st.form_submit_button(T("✅ Complete Registration","✅ पंजीकरण पूरा करें"))
    if sub:
        nm=name.strip(); ph=phone.strip(); em=email.strip()
        if not nm or not ph or not em: st.error("Fill all required fields")
        elif not ph.isdigit() or len(ph)!=10: st.error("Phone must be 10 digits")
        elif not re.match(r"^[\w\.\-\+]+@[\w\.\-]+\.\w+$",em): st.error("Invalid email")
        else:
            data={"name":nm,"age":age,"phone":ph,"email":em,"village":village,"district":district,"state":state,"lmp_date":str(lmp),"pregnancy_confirm_date":str(conf),"edd_date":str(edd),"current_week":wk,"trimester":tri,"stage_mode":stage_mode,"weight":wt,"height":ht,"bmi":bmi,"blood_group":bg,"previous_pregnancies":pp,"previous_complications":pc,"delivery_date":str(dd) if dd else None}
            uid=save_user(data); st.session_state["user_id"]=uid; st.session_state["user_data"]=data
            st.markdown(f'<div class="alert-success"><b>{T("✅ Registration Successful!","✅ पंजीकरण सफल!")}</b></div>', unsafe_allow_html=True)
            send_email(em,nm,wk,str(edd))


# ──────────── MATERNAL JOURNEY ────────────
elif page_key == "journey":
    st.markdown(f'<div class="section-header">{T("Maternal Journey Guide","मातृ यात्रा मार्गदर्शिका")}</div>', unsafe_allow_html=True)
    if need_user(): pass
    else:
        user_card(); u=st.session_state["user_data"]; wk=u["current_week"]
        if u["stage_mode"]=="Post-Delivery":
            st.markdown(f'<div class="alert-info">{T("Focus on recovery, breastfeeding, vaccines, mental health.","रिकवरी, स्तनपान, टीकाकरण, मानसिक स्वास्थ्य पर ध्यान दें।")}</div>', unsafe_allow_html=True)
        else:
            if wk<=12: msg=T("Start folic acid, early tests, register at PHC, learn warning signs.","फोलिक एसिड शुरू करें, जल्दी जाँच, PHC पंजीकरण, चेतावनी संकेत जानें।")
            elif wk<=26: msg=T("Nutrition, weight gain, anomaly scan, glucose test, safe exercise.","पोषण, वज़न, एनॉमली स्कैन, ग्लूकोज़ टेस्ट, सुरक्षित व्यायाम।")
            else: msg=T("Prepare for delivery, monitor danger signs, final ANC visits.","प्रसव तैयारी, खतरे संकेत, अंतिम ANC जाँच।")
            st.markdown(f'<div class="gov-card"><h4>{T("Current Guidance","वर्तमान मार्गदर्शन")}</h4><p>{msg}</p></div>', unsafe_allow_html=True)
            prog=min(wk/40*100,100)
            st.markdown(f'<div class="gov-card"><h4>{T("Progress","प्रगति")}</h4><div style="background:#e5e7eb;border-radius:10px;height:26px;overflow:hidden;"><div style="background:linear-gradient(90deg,#2563eb,#38a169);height:100%;width:{prog}%;border-radius:10px;display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:13px;">Week {wk}/40 ({prog:.0f}%)</div></div></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════
# 🌱 BABY DEVELOPMENT — ANIMATED (components.html)
# ══════════════════════════════════════════
elif page_key == "baby_dev":
    st.markdown(f'<div class="section-header">{T("🌱 Week-by-Week Baby Development","🌱 सप्ताह-दर-सप्ताह शिशु विकास")}</div>', unsafe_allow_html=True)

    u = st.session_state["user_data"]
    cur_wk = u["current_week"] if u and u["stage_mode"]=="Pregnancy" else 20
    if u: user_card()

    week_list = sorted(BABY_WEEKS.keys())
    closest = min(week_list, key=lambda x: abs(x - cur_wk))
    sel_wk = st.select_slider(T("Select Week","सप्ताह चुनें"), options=week_list, value=closest)
    w = BABY_WEEKS[sel_wk]

    tri_label = T("First Trimester","पहली तिमाही") if sel_wk<=12 else T("Second Trimester","दूसरी तिमाही") if sel_wk<=26 else T("Third Trimester","तीसरी तिमाही")
    tri_color = "#2563eb" if sel_wk<=12 else "#12b76a" if sel_wk<=26 else "#f79009"
    prog_pct = min(sel_wk/40*100, 100)

    dev_text = w["dev_hi"] if L=="hi" else w["dev"]
    mom_text = w["mom_hi"] if L=="hi" else w["mom"]
    tip_text = w["tip_hi"] if L=="hi" else w["tip"]
    size_label = T("Baby Size","शिशु का आकार")
    wt_label = T("Weight","वज़न")
    ln_label = T("Length","लंबाई")
    dev_label = T("Baby's Development","शिशु का विकास")
    mom_label = T("Mother's Body Changes","माँ के शरीर में बदलाव")
    tip_label = T("Tips for This Week","इस सप्ताह के सुझाव")
    wk_label = T("Week","सप्ताह")

    # ANIMATED HTML via components.html (renders perfectly)
    animated_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700;800&display=swap');
        * {{ margin:0; padding:0; box-sizing:border-box; }}
        body {{ font-family:'Noto Sans',sans-serif; background:transparent; }}

        @keyframes fadeInUp {{
            from {{ opacity:0; transform:translateY(30px); }}
            to {{ opacity:1; transform:translateY(0); }}
        }}
        @keyframes pulse {{
            0%,100% {{ transform:scale(1); }}
            50% {{ transform:scale(1.15); }}
        }}
        @keyframes glow {{
            0%,100% {{ box-shadow:0 0 10px rgba(37,99,235,.2); }}
            50% {{ box-shadow:0 0 25px rgba(37,99,235,.4); }}
        }}
        @keyframes slideRight {{
            from {{ width:0%; }}
            to {{ width:{prog_pct}%; }}
        }}
        @keyframes bounceIn {{
            0% {{ transform:scale(0.3); opacity:0; }}
            50% {{ transform:scale(1.05); }}
            70% {{ transform:scale(0.95); }}
            100% {{ transform:scale(1); opacity:1; }}
        }}

        .card {{
            background:linear-gradient(135deg,#f0f9ff,#fff);
            border:2px solid #bfdbfe;
            border-left:8px solid {tri_color};
            border-radius:18px;
            padding:28px;
            animation:fadeInUp 0.6s ease-out;
        }}
        .header-row {{
            display:flex; align-items:center; gap:14px; flex-wrap:wrap;
            margin-bottom:18px;
        }}
        .week-badge {{
            background:linear-gradient(90deg,#2563eb,#1d4ed8);
            color:#fff; padding:8px 22px; border-radius:22px;
            font-weight:800; font-size:18px;
            animation:bounceIn 0.8s ease-out;
        }}
        .tri-badge {{
            background:{tri_color}; color:#fff; padding:5px 16px;
            border-radius:16px; font-weight:700; font-size:13px;
            animation:fadeInUp 0.8s ease-out 0.2s both;
        }}
        .size-box {{
            display:flex; align-items:center; gap:16px;
            background:rgba(37,99,235,.06); border-radius:14px;
            padding:16px 20px; margin:16px 0;
            animation:fadeInUp 0.7s ease-out 0.3s both;
        }}
        .size-emoji {{
            font-size:56px;
            animation:pulse 2s ease-in-out infinite;
        }}
        .size-name {{
            font-size:20px; font-weight:800; color:#1d4ed8;
        }}
        .size-detail {{
            font-size:13px; color:#667085; margin-top:2px;
        }}
        .section {{
            margin-top:18px; padding:14px 18px;
            background:#fff; border-radius:12px;
            border:1px solid #e5e7eb;
        }}
        .s1 {{ animation:fadeInUp 0.7s ease-out 0.4s both; }}
        .s2 {{ animation:fadeInUp 0.7s ease-out 0.6s both; }}
        .s3 {{ animation:fadeInUp 0.7s ease-out 0.8s both; border-left:4px solid #12b76a; }}
        .section h3 {{
            font-size:15px; font-weight:700; color:#0b3b78;
            margin-bottom:8px;
        }}
        .section p {{
            font-size:14px; color:#374151; line-height:1.7;
        }}
        .progress-container {{
            margin-top:20px;
            animation:fadeInUp 0.7s ease-out 1s both;
        }}
        .progress-label {{
            font-size:12px; color:#667085; margin-bottom:6px;
        }}
        .progress-bar {{
            background:#e5e7eb; border-radius:12px; height:22px; overflow:hidden;
            animation:glow 2s ease-in-out infinite;
        }}
        .progress-fill {{
            background:linear-gradient(90deg,#2563eb,{tri_color});
            height:100%; border-radius:12px;
            display:flex; align-items:center; justify-content:center;
            color:#fff; font-weight:700; font-size:12px;
            animation:slideRight 1.5s ease-out 1.2s both;
        }}
    </style>
    </head>
    <body>
    <div class="card">
        <div class="header-row">
            <div class="week-badge">{wk_label} {sel_wk}</div>
            <div class="tri-badge">{tri_label}</div>
        </div>

        <div class="size-box">
            <div class="size-emoji">{w['emoji']}</div>
            <div>
                <div class="size-name">{size_label}: {w['size']}</div>
                <div class="size-detail">{wt_label}: {w['wt']} | {ln_label}: {w['ln']}</div>
            </div>
        </div>

        <div class="section s1">
            <h3>👶 {dev_label}</h3>
            <p>{dev_text}</p>
        </div>

        <div class="section s2">
            <h3>🤰 {mom_label}</h3>
            <p>{mom_text}</p>
        </div>

        <div class="section s3">
            <h3>💡 {tip_label}</h3>
            <p>{tip_text}</p>
        </div>

        <div class="progress-container">
            <div class="progress-label">{T("Pregnancy Progress","गर्भावस्था प्रगति")}</div>
            <div class="progress-bar">
                <div class="progress-fill">{wk_label} {sel_wk}/40 ({prog_pct:.0f}%)</div>
            </div>
        </div>
    </div>
    </body>
    </html>
    """
    components.html(animated_html, height=620, scrolling=True)

    # Timeline
    if st.checkbox(T("Show All Weeks Timeline","सभी सप्ताह की समयरेखा दिखाएँ")):
        for wn in week_list:
            wd = BABY_WEEKS[wn]
            tc = "#2563eb" if wn<=12 else "#12b76a" if wn<=26 else "#f79009"
            dev = wd["dev_hi"] if L=="hi" else wd["dev"]
            hl = "border:2px solid #d92d20;background:#fff5f5;" if wn==closest else ""
            st.markdown(f'<div style="display:flex;gap:12px;margin-bottom:10px;padding:10px 14px;border-radius:10px;background:#fff;border:1px solid #e5e7eb;{hl}"><div style="width:12px;height:12px;border-radius:50%;background:{tc};margin-top:5px;flex-shrink:0;"></div><div><b>Week {wn}</b> — {wd["emoji"]} {wd["size"]}<br><span style="color:#667085;font-size:13px;">{dev[:100]}...</span></div></div>', unsafe_allow_html=True)


# ──────────── HEALTH TRACKER ────────────
elif page_key == "health":
    st.markdown(f'<div class="section-header">{T("Daily Health Monitoring","दैनिक स्वास्थ्य निगरानी")}</div>', unsafe_allow_html=True)
    if need_user(): pass
    else:
        user_card(); u = st.session_state["user_data"]
        c1,c2,c3 = st.columns(3)
        with c1:
            weight=st.number_input(T("Weight (kg)","वज़न (किग्रा)"),30.0,160.0,float(u["weight"]),0.5)
            temperature=st.number_input(T("Temperature (°F)","तापमान (°F)"),95.0,105.0,98.6,0.1)
        with c2:
            bp_sys=st.number_input(T("BP Systolic","BP सिस्टोलिक"),70,220,120)
            bp_dia=st.number_input(T("BP Diastolic","BP डायस्टोलिक"),40,140,80)
        with c3:
            hemoglobin=st.number_input(T("Hemoglobin (g/dL)","हीमोग्लोबिन"),4.0,18.0,11.0,0.1)
            blood_sugar=st.number_input(T("Blood Sugar (mg/dL)","रक्त शर्करा"),50.0,400.0,100.0,1.0)
        symptoms=st.multiselect(T("Symptoms Today","आज के लक्षण"),["Headache","Swelling","Bleeding","Blurred vision","Severe nausea","Chest pain","Reduced baby movement","Fever","Back pain","Difficulty breathing","No symptoms"])
        c4,c5,c6 = st.columns(3)
        with c4: water=st.slider(T("Water (glasses)","पानी (गिलास)"),0,15,8)
        with c5: sleep=st.slider(T("Sleep (hours)","नींद (घंटे)"),0,14,7)
        with c6: mood=st.selectbox(T("Mood","मनोदशा"),["Very Sad","Sad","Okay","Good","Very Happy"])
        if st.button(T("💾 Save Health Log","💾 स्वास्थ्य रिकॉर्ड सहेजें")):
            save_health_log(st.session_state["user_id"],{"weight":weight,"bp_systolic":bp_sys,"bp_diastolic":bp_dia,"hemoglobin":hemoglobin,"blood_sugar":blood_sugar,"temperature":temperature,"symptoms":symptoms,"water_intake":water,"sleep_hours":sleep,"mood":mood})
            st.markdown(f'<div class="alert-success">{T("Health log saved!","स्वास्थ्य रिकॉर्ड सहेजा गया!")}</div>', unsafe_allow_html=True)
            # Show alerts
            if bp_sys>140 or bp_dia>90: st.markdown(f'<div class="alert-danger">{T("⚠️ High BP detected!","⚠️ उच्च रक्तचाप!")}</div>', unsafe_allow_html=True)
            if hemoglobin<7: st.markdown(f'<div class="alert-danger">{T("⚠️ Severe anemia!","⚠️ गंभीर एनीमिया!")}</div>', unsafe_allow_html=True)
            elif hemoglobin<11: st.markdown(f'<div class="alert-warning">{T("⚠️ Low hemoglobin","⚠️ कम हीमोग्लोबिन")}</div>', unsafe_allow_html=True)
            if blood_sugar>200: st.markdown(f'<div class="alert-danger">{T("⚠️ Very high blood sugar!","⚠️ बहुत अधिक रक्त शर्करा!")}</div>', unsafe_allow_html=True)
            if "Bleeding" in symptoms: st.markdown(f'<div class="alert-danger">{T("🚨 Bleeding reported — seek medical help!","🚨 रक्तस्राव — चिकित्सा सहायता लें!")}</div>', unsafe_allow_html=True)


# ──────────── MEDICINE ────────────
elif page_key == "medicine":
    st.markdown(f'<div class="section-header">{T("Medicine & Supplement Compliance","दवाई अनुपालन")}</div>', unsafe_allow_html=True)
    if need_user(): pass
    else:
        user_card(); u = st.session_state["user_data"]
        if u["stage_mode"]=="Post-Delivery":
            meds=[("Iron / आयरन","1 tablet","Night",T("Recovery","रिकवरी")),("Calcium / कैल्शियम","500mg","Morning",T("Bone support","हड्डी सहायता")),("Vitamin A","As prescribed","As advised",T("Postnatal recovery","प्रसवोत्तर रिकवरी"))]
        else:
            wk=u["current_week"]
            if wk<=12: meds=[("Folic Acid / फोलिक एसिड","400mcg","Morning",T("Baby brain development","शिशु मस्तिष्क विकास")),("Iron+Folic Acid (IFA)","1 tablet","Night",T("Prevents anemia","एनीमिया रोकता है"))]
            elif wk<=26: meds=[("IFA","1 tablet","Night",T("Blood health","रक्त स्वास्थ्य")),("Calcium","500mg","Morning",T("Bone development","हड्डी विकास")),("Vitamin D","As prescribed","With meals",T("Calcium absorption","कैल्शियम अवशोषण"))]
            else: meds=[("IFA","1 tablet","Night",T("Blood health","रक्त स्वास्थ्य")),("Calcium","500mg","Morning",T("Late pregnancy","देर गर्भावस्था")),("TT Vaccine Reminder","Scheduled","Health center",T("Tetanus protection","टेटनस सुरक्षा"))]
        tk=0
        for i,(nm,dose,tm,why) in enumerate(meds):
            c1,c2=st.columns([4,1])
            with c1: st.markdown(f'<div class="gov-card"><b>{nm}</b><br>{T("Dose","खुराक")}: {dose} | {T("When","कब")}: {tm}<br>{T("Why","क्यों")}: {why}</div>', unsafe_allow_html=True)
            with c2:
                if st.checkbox("✓",key=f"med_{i}"): tk+=1
        if st.button(T("💾 Save Compliance","💾 अनुपालन सहेजें")):
            comp=(tk/len(meds))*100 if meds else 0
            taken=[m[0] for i,m in enumerate(meds) if st.session_state.get(f"med_{i}",False)]
            save_medicine_log(st.session_state["user_id"],taken,comp)
            if comp==100: st.markdown(f'<div class="alert-success">{T("100% compliance! Excellent!","100% अनुपालन! उत्कृष्ट!")}</div>', unsafe_allow_html=True)
            elif comp>=50: st.markdown(f'<div class="alert-warning">{T("Partial compliance. Some missed.","आंशिक अनुपालन। कुछ छूट गया।")}</div>', unsafe_allow_html=True)
            else: st.markdown(f'<div class="alert-danger">{T("Low compliance! Take medicines regularly.","कम अनुपालन! नियमित दवाई लें।")}</div>', unsafe_allow_html=True)


# ──────────── NUTRITION ────────────
elif page_key == "nutrition":
    st.markdown(f'<div class="section-header">{T("Nutrition Guide & Food Logger","पोषण मार्गदर्शिका और फूड लॉगर")}</div>', unsafe_allow_html=True)
    if need_user(): pass
    else:
        user_card(); u = st.session_state["user_data"]
        if u["stage_mode"]=="Post-Delivery":
            st.markdown(f'<div class="alert-info">{T("Focus: Recovery nutrition, hydration, iron, calcium, breastfeeding foods.","फोकस: रिकवरी पोषण, पानी, आयरन, कैल्शियम, स्तनपान भोजन।")}</div>', unsafe_allow_html=True)
        else:
            wk=u["current_week"]
            if wk<=12: st.markdown(f'<div class="alert-info">{T("Focus: Folic acid, iron, light foods, fruits, hydration.","फोकस: फोलिक एसिड, आयरन, हल्का भोजन, फल, पानी।")}</div>', unsafe_allow_html=True)
            elif wk<=26: st.markdown(f'<div class="alert-info">{T("Focus: Protein, calcium, iron, milk, eggs, dal, curd, green vegetables.","फोकस: प्रोटीन, कैल्शियम, आयरन, दूध, अंडे, दाल, दही, हरी सब्जियाँ।")}</div>', unsafe_allow_html=True)
            else: st.markdown(f'<div class="alert-info">{T("Focus: Iron, hydration, protein, energy foods, calcium.","फोकस: आयरन, पानी, प्रोटीन, ऊर्जा भोजन, कैल्शियम।")}</div>', unsafe_allow_html=True)

        tab1,tab2=st.tabs([T("Food Log","फूड लॉग"),T("Nutrition Advice","पोषण सलाह")])
        with tab1:
            bf=st.multiselect(T("Breakfast","नाश्ता"),["Roti","Paratha","Poha","Upma","Daliya","Egg","Milk","Banana","Apple","Sprouts","Curd"])
            lu=st.multiselect(T("Lunch","दोपहर"),["Rice","Roti","Dal","Rajma","Green leafy vegetables","Mixed vegetables","Curd","Egg","Fish","Chicken"])
            sn=st.multiselect(T("Snack","नाश्ता"),["Fruit","Milk","Roasted chana","Peanuts","Sprouts","Juice","Dry fruits"])
            dn=st.multiselect(T("Dinner","रात"),["Roti","Rice","Dal","Sabzi","Khichdi","Curd","Egg","Soup","Fruit","Milk"])
            if st.button(T("🔍 Analyze Nutrition","🔍 पोषण विश्लेषण")):
                foods=bf+lu+sn+dn
                pr={"Dal","Rajma","Egg","Milk","Curd","Fish","Chicken","Sprouts"}
                ir={"Green leafy vegetables","Dal","Rajma","Dry fruits","Peanuts","Sprouts"}
                ca={"Milk","Curd"}; vi={"Fruit","Apple","Banana","Juice","Green leafy vegetables","Mixed vegetables"}
                cb={"Rice","Roti","Paratha","Poha","Upma","Daliya","Khichdi"}
                score=sum([any(f in pr for f in foods),any(f in ir for f in foods),any(f in ca for f in foods),any(f in vi for f in foods),any(f in cb for f in foods)])
                save_nutrition_log(st.session_state["user_id"],bf,lu,sn,dn,score)
                lbl=T("Diet Score","आहार स्कोर")
                if score==5: st.markdown(f'<div class="alert-success"><b>{lbl}: 5/5 — {T("Excellent!","उत्कृष्ट!")}</b></div>', unsafe_allow_html=True)
                elif score>=3: st.markdown(f'<div class="alert-warning"><b>{lbl}: {score}/5 — {T("Good, needs improvement","अच्छा, सुधार आवश्यक")}</b></div>', unsafe_allow_html=True)
                else: st.markdown(f'<div class="alert-danger"><b>{lbl}: {score}/5 — {T("Major gaps!","प्रमुख कमियाँ!")}</b></div>', unsafe_allow_html=True)
                # Show what's missing
                gaps=[]
                if not any(f in pr for f in foods): gaps.append(T("Protein (Dal, Egg, Milk)","प्रोटीन (दाल, अंडा, दूध)"))
                if not any(f in ir for f in foods): gaps.append(T("Iron (Green vegs, Rajma)","आयरन (हरी सब्जी, राजमा)"))
                if not any(f in ca for f in foods): gaps.append(T("Calcium (Milk, Curd)","कैल्शियम (दूध, दही)"))
                if not any(f in vi for f in foods): gaps.append(T("Vitamins (Fruits, Vegetables)","विटामिन (फल, सब्जी)"))
                if not any(f in cb for f in foods): gaps.append(T("Carbohydrates (Roti, Rice)","कार्बोहाइड्रेट (रोटी, चावल)"))
                if gaps:
                    st.markdown(f'<div class="alert-warning"><b>{T("Missing","कमी")}:</b> {", ".join(gaps)}</div>', unsafe_allow_html=True)
        with tab2:
            st.markdown(f"""
            <div class="gov-card">
            <h4>{T("Recommended Foods","अनुशंसित भोजन")}</h4>
            <ul>
            <li><b>{T("Protein","प्रोटीन")}:</b> {T("Dal, eggs, milk, curd, sprouts, paneer","दाल, अंडे, दूध, दही, अंकुर, पनीर")}</li>
            <li><b>{T("Iron","आयरन")}:</b> {T("Green leafy vegetables, jaggery, dates, rajma, beetroot","हरी पत्तेदार सब्जियाँ, गुड़, खजूर, राजमा, चुकंदर")}</li>
            <li><b>{T("Calcium","कैल्शियम")}:</b> {T("Milk, curd, paneer, ragi","दूध, दही, पनीर, रागी")}</li>
            <li><b>{T("Vitamin C","विटामिन C")}:</b> {T("Orange, lemon, tomato, amla","संतरा, नींबू, टमाटर, आँवला")}</li>
            <li><b>{T("Fiber","फाइबर")}:</b> {T("Whole grains, oats, fruits, vegetables","साबुत अनाज, ओट्स, फल, सब्जियाँ")}</li>
            <li><b>{T("Hydration","जलयोजन")}:</b> {T("8-10 glasses water, coconut water, buttermilk","8-10 गिलास पानी, नारियल पानी, छाछ")}</li>
            </ul></div>
            """, unsafe_allow_html=True)


# ──────────── YOGA ────────────
elif page_key == "yoga":
    st.markdown(f'<div class="section-header">{T("Yoga, Meditation & Exercise","योग, ध्यान और व्यायाम")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="alert-warning"><b>{T("⚠️ Consult doctor before exercising. Stop if pain/bleeding/dizziness.","⚠️ व्यायाम से पहले डॉक्टर से सलाह लें। दर्द/रक्तस्राव/चक्कर आने पर रुकें।")}</b></div>', unsafe_allow_html=True)
    u=st.session_state["user_data"]
    if u and u["stage_mode"]=="Post-Delivery": stage="post"
    elif u and u["current_week"]<=12: stage="first"
    elif u and u["current_week"]<=26: stage="second"
    elif u: stage="third"
    else: stage="first"
    t1,t2,t3=st.tabs([T("🧘 Yoga Videos","🧘 योग वीडियो"),T("🧠 Meditation","🧠 ध्यान"),T("🌬️ Breathing","🌬️ साँस के व्यायाम")])
    with t1:
        for v in YOGA_VIDEOS.get(stage,[]):
            st.markdown(f'<div class="video-card"><h4>🎬 {v["t"]}</h4><p>{v["d"]}</p></div>', unsafe_allow_html=True)
            embed_yt(v["id"])
    with t2:
        for v in MED_VIDEOS:
            st.markdown(f'<div class="video-card"><h4>🧘 {v["t"]}</h4><p>{v["d"]}</p></div>', unsafe_allow_html=True)
            embed_yt(v["id"])
        st.markdown(f"""<div class="gov-card"><h4>{T("Quick Meditation Guide","त्वरित ध्यान मार्गदर्शिका")}</h4><ol>
        <li>{T("Find quiet space. Sit comfortably.","शांत जगह खोजें। आराम से बैठें।")}</li>
        <li>{T("Close eyes. 3 deep breaths.","आँखें बंद करें। 3 गहरी साँसें।")}</li>
        <li>{T("Body scan: relax head to toe.","बॉडी स्कैन: सिर से पैर तक आराम करें।")}</li>
        <li>{T("Place hands on belly. Feel baby.","हाथ पेट पर रखें। शिशु को महसूस करें।")}</li>
        <li>{T("Repeat: 'My body is strong. My baby is safe.'","दोहराएँ: 'मेरा शरीर मजबूत है। मेरा शिशु सुरक्षित है।'")}</li>
        <li>{T("Breathe naturally 5-10 minutes.","5-10 मिनट प्राकृतिक साँस लें।")}</li></ol></div>""", unsafe_allow_html=True)
    with t3:
        for v in BREATH_VIDEOS:
            st.markdown(f'<div class="video-card"><h4>🌬️ {v["t"]}</h4><p>{v["d"]}</p></div>', unsafe_allow_html=True)
            embed_yt(v["id"])
        techs = [
            (T("4-7-8 Breathing","4-7-8 श्वास"),T("Inhale 4 counts → Hold 7 → Exhale 8. Repeat 4 cycles.","4 गिनती साँस लें → 7 रोकें → 8 छोड़ें। 4 बार दोहराएँ।")),
            (T("Anulom Vilom","अनुलोम विलोम"),T("Close right nostril→ Inhale left 4 → Close left→ Exhale right 4. Repeat 10x.","दायाँ बंद→ बाएँ से 4 गिनती साँस→ बायाँ बंद→ दाएँ से छोड़ें। 10 बार।")),
            (T("Deep Belly Breathing","गहरी पेट की साँस"),T("Hands on belly → Inhale through nose filling belly → Exhale slowly. 10 times.","हाथ पेट पर → नाक से साँस लेकर पेट भरें → धीरे छोड़ें। 10 बार।")),
        ]
        for nm,desc in techs:
            st.markdown(f'<div class="gov-card"><h4>🌬️ {nm}</h4><p>{desc}</p></div>', unsafe_allow_html=True)


# ──────────── RISK ASSESSMENT ────────────
elif page_key == "risk":
    st.markdown(f'<div class="section-header">{T("AI Risk Assessment","AI जोखिम मूल्यांकन")}</div>', unsafe_allow_html=True)
    if need_user(): pass
    else:
        user_card(); u=st.session_state["user_data"]
        c1,c2=st.columns(2)
        with c1:
            age=st.number_input(T("Age","उम्र"),15,50,u["age"],key="ra")
            wt=st.number_input(T("Weight","वज़न"),30.0,160.0,float(u["weight"]),key="rw")
            ht=st.number_input(T("Height","ऊँचाई"),120,210,int(u["height"]),key="rh")
            bp_s=st.number_input("BP Systolic",70,220,120,key="rs")
        with c2:
            bp_d=st.number_input("BP Diastolic",40,140,80,key="rd")
            hb=st.number_input(T("Hemoglobin","हीमोग्लोबिन"),4.0,18.0,11.0,key="rhb")
            sugar=st.number_input(T("Blood Sugar","रक्त शर्करा"),50.0,400.0,100.0,key="rsu")
            week=st.number_input(T("Week","सप्ताह"),1,42,max(1,u["current_week"]),key="rwk")
        prev=st.selectbox(T("Previous Complications?","पिछली जटिलताएँ?"),["No","Yes"],key="rp")
        bmi=calc_bmi(wt,ht)
        st.markdown(f'<div class="alert-info"><b>BMI:</b> {bmi}</div>', unsafe_allow_html=True)
        if st.button(T("🔍 Predict Risk","🔍 जोखिम पता करें")):
            X=np.array([[age,bmi,bp_s,bp_d,hb,sugar,1 if prev=="Yes" else 0,week]])
            pred=risk_model.predict(X)[0]; probs=risk_model.predict_proba(X)[0]
            labels={0:T("LOW RISK","कम जोखिम"),1:T("MEDIUM RISK","मध्यम जोखिम"),2:T("HIGH RISK","उच्च जोखिम")}
            save_risk_log(st.session_state["user_id"],labels[pred],probs[0],probs[1],probs[2])
            cls={0:"alert-success",1:"alert-warning",2:"alert-danger"}
            st.markdown(f'<div class="{cls[pred]}"><b>{labels[pred]}</b></div>', unsafe_allow_html=True)
            fig=go.Figure(data=[go.Bar(x=[T("Low","कम"),T("Medium","मध्यम"),T("High","उच्च")],y=[probs[0]*100,probs[1]*100,probs[2]*100],marker_color=["#12b76a","#f79009","#d92d20"],text=[f"{p*100:.1f}%" for p in probs],textposition="auto")])
            fig.update_layout(height=380,title=T("Risk Distribution","जोखिम वितरण"),yaxis_title="%")
            st.plotly_chart(fig,use_container_width=True)
            # Factor analysis
            st.markdown(f'<div class="section-header-orange">{T("Risk Factors","जोखिम कारक")}</div>', unsafe_allow_html=True)
            if age<20: st.write(T("⚠️ Age below 20","⚠️ उम्र 20 से कम"))
            elif age>35: st.write(T("⚠️ Age above 35","⚠️ उम्र 35 से अधिक"))
            else: st.write(T("✅ Age OK","✅ उम्र ठीक"))
            if bmi<18.5: st.write(f"⚠️ BMI {bmi} — {T('Underweight','कम वज़न')}")
            elif bmi>30: st.write(f"⚠️ BMI {bmi} — {T('Obese','मोटापा')}")
            else: st.write(f"✅ BMI {bmi} — {T('Healthy','स्वस्थ')}")
            if bp_s>140 or bp_d>90: st.write(T("🔴 High BP — preeclampsia risk","🔴 उच्च BP — प्री-एक्लेम्पसिया जोखिम"))
            else: st.write(T("✅ BP normal","✅ BP सामान्य"))
            if hb<7: st.write(T("🔴 Severe anemia","🔴 गंभीर एनीमिया"))
            elif hb<11: st.write(T("⚠️ Mild anemia","⚠️ हल्का एनीमिया"))
            else: st.write(T("✅ Hemoglobin OK","✅ हीमोग्लोबिन ठीक"))
            if sugar>200: st.write(T("🔴 Very high sugar — gestational diabetes","🔴 बहुत अधिक शर्करा — गर्भकालीन मधुमेह"))
            elif sugar>140: st.write(T("⚠️ Elevated sugar","⚠️ बढ़ी शर्करा"))
            else: st.write(T("✅ Sugar OK","✅ शर्करा ठीक"))


# ──────────── CHECKUP SCHEDULE ────────────
elif page_key == "checkup":
    st.markdown(f'<div class="section-header">{T("ANC & PNC Schedule","ANC और PNC अनुसूची")}</div>', unsafe_allow_html=True)
    c1,c2=st.columns(2)
    with c1:
        st.markdown(f"##### {T('Antenatal (ANC)','प्रसव पूर्व (ANC)')}")
        st.dataframe(pd.DataFrame({"Visit":["ANC 1","ANC 2","ANC 3","ANC 4"],"When":[T("Before 12 wks","12 सप्ताह से पहले"),T("14-26 wks","14-26 सप्ताह"),T("28-32 wks","28-32 सप्ताह"),T("36+ wks","36+ सप्ताह")],"Services":[T("Registration, blood tests, BP","पंजीकरण, रक्त जाँच, BP"),T("Ultrasound, glucose, TT","अल्ट्रासाउंड, ग्लूकोज़, TT"),T("Hemoglobin, BP, fetal check","हीमोग्लोबिन, BP, शिशु जाँच"),T("Birth prep, final checks","प्रसव तैयारी, अंतिम जाँच")]}),use_container_width=True,hide_index=True)
    with c2:
        st.markdown(f"##### {T('Postnatal (PNC)','प्रसव बाद (PNC)')}")
        st.dataframe(pd.DataFrame({"Visit":["PNC 1","PNC 2","PNC 3"],"When":[T("Within 48 hrs","48 घंटे में"),T("Day 3-7","दिन 3-7"),T("Day 42","दिन 42")],"Services":[T("Mother & newborn check","माँ-शिशु जाँच"),T("Breastfeeding check","स्तनपान जाँच"),T("Full postnatal review","पूर्ण प्रसवोत्तर समीक्षा")]}),use_container_width=True,hide_index=True)


# ──────────── GOVERNMENT BENEFITS ────────────
elif page_key == "govt":
    st.markdown(f'<div class="section-header">{T("Government Scheme Eligibility","सरकारी योजना पात्रता")}</div>', unsafe_allow_html=True)
    if need_user(): pass
    else:
        user_card()
        c1,c2=st.columns(2)
        with c1:
            area=st.selectbox(T("Area","क्षेत्र"),["Rural","Urban"])
            income=st.selectbox(T("Income","आय"),["Below 1 Lakh (BPL)","1-3 Lakh","3-5 Lakh","Above 5 Lakh"])
            first=st.selectbox(T("First live birth?","पहला जन्म?"),["Yes","No"])
        with c2:
            deliv=st.selectbox(T("Delivery Place","प्रसव स्थान"),["Government Hospital","Private Hospital","Not Decided"])
            aadhar=st.selectbox(T("Has Aadhaar?","आधार है?"),["Yes","No"])
            bank=st.selectbox(T("Has Bank Account?","बैंक खाता?"),["Yes","No"])
        if st.button(T("Check Benefits","लाभ जाँचें")):
            total=0
            st.markdown(f'<div class="section-header-orange">{T("Eligible Schemes","पात्र योजनाएँ")}</div>', unsafe_allow_html=True)
            if area=="Rural" or income=="Below 1 Lakh (BPL)":
                amt=1400 if area=="Rural" else 1000; total+=amt
                st.markdown(f'<div class="scheme-card"><h4>1. Janani Suraksha Yojana (JSY)</h4><div class="amount">₹{amt}</div><p>{T("Cash for institutional delivery. Register through ASHA worker.","संस्थागत प्रसव के लिए नकद। ASHA कार्यकर्ता से पंजीकरण।")}</p><p><b>{T("Documents","दस्तावेज़")}:</b> {T("Aadhaar, MCP card, bank details","आधार, MCP कार्ड, बैंक विवरण")}</p></div>', unsafe_allow_html=True)
            if first=="Yes":
                total+=5000
                st.markdown(f'<div class="scheme-card"><h4>2. Pradhan Mantri Matru Vandana Yojana (PMMVY)</h4><div class="amount">₹5,000</div><p>{T("Cash transfer in installments for first birth. Apply via Anganwadi.","पहले जन्म के लिए किस्तों में नकद। आँगनवाड़ी से आवेदन।")}</p></div>', unsafe_allow_html=True)
            if deliv=="Government Hospital":
                st.markdown(f'<div class="scheme-card"><h4>3. Janani Shishu Suraksha Karyakram (JSSK)</h4><div class="amount">{T("Free Services","मुफ्त सेवाएँ")}</div><p>{T("Free delivery, C-section, medicines, diagnostics, blood, diet, transport.","मुफ्त प्रसव, सी-सेक्शन, दवाइयाँ, जाँच, रक्त, आहार, परिवहन।")}</p></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="scheme-card"><h4>4. Poshan Abhiyaan</h4><div class="amount">{T("Nutrition Support","पोषण सहायता")}</div><p>{T("Supplementary nutrition through Anganwadi.","आँगनवाड़ी से पूरक पोषण।")}</p></div>', unsafe_allow_html=True)
            if income in ["Below 1 Lakh (BPL)","1-3 Lakh"]:
                st.markdown(f'<div class="scheme-card"><h4>5. Ayushman Bharat (PM-JAY)</h4><div class="amount">{T("Up to ₹5 Lakh","₹5 लाख तक")}</div><p>{T("Hospitalization coverage for eligible families.","पात्र परिवारों के लिए अस्पताल में भर्ती कवरेज।")}</p></div>', unsafe_allow_html=True)
            if aadhar=="No": st.markdown(f'<div class="alert-warning">{T("Aadhaar missing — many schemes need it.","आधार नहीं — कई योजनाओं में ज़रूरी।")}</div>', unsafe_allow_html=True)
            if bank=="No": st.markdown(f'<div class="alert-warning">{T("Bank account missing — cash benefits need it.","बैंक खाता नहीं — नकद लाभ के लिए ज़रूरी।")}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="alert-success"><b>{T("Total Estimated Cash","कुल अनुमानित नकद")}: ₹{total:,}+</b></div>', unsafe_allow_html=True)


# ──────────── POST-DELIVERY ────────────
elif page_key == "postdelivery":
    st.markdown(f'<div class="section-header">{T("Post-Delivery Care","प्रसव बाद देखभाल")}</div>', unsafe_allow_html=True)
    if need_user(): pass
    else:
        user_card()
        st.markdown(f"""<div class="gov-card"><h4>{T("Postnatal Checklist","प्रसवोत्तर चेकलिस्ट")}</h4><ul>
        <li>{T("Monitor bleeding, fever, wound healing","रक्तस्राव, बुखार, घाव भरने की निगरानी")}</li>
        <li>{T("Breastfeeding support & hydration","स्तनपान सहायता और पानी")}</li>
        <li>{T("Continue iron & calcium","आयरन और कैल्शियम जारी रखें")}</li>
        <li>{T("Newborn vaccination schedule","नवजात टीकाकरण अनुसूची")}</li>
        <li>{T("PNC visits: 48hrs, Day 3-7, Day 42","PNC: 48 घंटे, दिन 3-7, दिन 42")}</li>
        <li>{T("Watch for depression symptoms","अवसाद के लक्षण देखें")}</li></ul></div>""", unsafe_allow_html=True)
        c1,c2=st.columns(2)
        with c1:
            bleeding=st.selectbox(T("Bleeding","रक्तस्राव"),["Normal","Heavy","Irregular"])
            feeding=st.selectbox(T("Breastfeeding","स्तनपान"),["Going well","Difficulty latching","Low milk","Not started"])
            wound=st.selectbox(T("Wound Healing","घाव"),["Healing well","Some pain","Infection signs","N/A"])
        with c2:
            fever=st.selectbox(T("Fever","बुखार"),["No","Yes"])
            bwt=st.selectbox(T("Baby Weight Gain","शिशु वज़न"),["Normal","Slow","Not sure"])
            vacc=st.multiselect(T("Vaccines Given","दिए गए टीके"),["BCG","OPV-0","Hepatitis B"])
        if st.button(T("📋 Review Status","📋 स्थिति समीक्षा")):
            alerts=[]
            if bleeding!="Normal": alerts.append(("alert-warning",T("Abnormal bleeding","असामान्य रक्तस्राव")))
            if feeding!="Going well": alerts.append(("alert-warning",T("Breastfeeding support needed","स्तनपान सहायता चाहिए")))
            if wound=="Infection signs": alerts.append(("alert-danger",T("Wound infection — see doctor!","घाव संक्रमण — डॉक्टर को दिखाएँ!")))
            if fever=="Yes": alerts.append(("alert-danger",T("Postnatal fever — evaluate!","प्रसवोत्तर बुखार — जाँच कराएँ!")))
            if bwt=="Slow": alerts.append(("alert-warning",T("Slow baby weight gain","शिशु वज़न धीमा")))
            if not vacc: alerts.append(("alert-warning",T("No vaccines marked","कोई टीका नहीं लगा")))
            if alerts:
                for c,m in alerts: st.markdown(f'<div class="{c}">{m}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="alert-success">{T("Status stable for mother & baby.","माँ और शिशु की स्थिति स्थिर।")}</div>', unsafe_allow_html=True)


# ──────────── PPD SCREENING ────────────
elif page_key == "ppd":
    st.markdown(f'<div class="section-header">{T("Postpartum Depression Screening (EPDS)","प्रसवोत्तर अवसाद जाँच (EPDS)")}</div>', unsafe_allow_html=True)
    if need_user(): pass
    else:
        user_card()
        qs = [
            T("I have been able to laugh","मैं हँस पाई हूँ"),
            T("I have looked forward to things","मैंने चीज़ों का आनंद लिया"),
            T("I blamed myself unnecessarily","अनावश्यक दोषी महसूस किया"),
            T("I felt anxious for no reason","बिना कारण चिंतित"),
            T("I felt scared for no reason","बिना कारण डर लगा"),
            T("Things getting too much","चीज़ें भारी लगीं"),
            T("So unhappy, difficulty sleeping","इतनी दुखी कि नींद न आई"),
            T("I have felt sad","दुखी महसूस किया"),
            T("I have been crying","रोई"),
            T("Thought of harming myself","खुद को नुकसान का विचार"),
        ]
        opts = [f"(0) {T('Not at all','बिल्कुल नहीं')}",f"(1) {T('Sometimes','कभी-कभी')}",f"(2) {T('Often','अक्सर')}",f"(3) {T('Most of the time','अधिकांश समय')}"]
        responses=[]
        for i,q in enumerate(qs,1):
            responses.append(st.radio(f"{i}. {q}", opts, key=f"ppd_{i}_{st.session_state['user_id']}"))
        if st.button(T("Calculate Score","स्कोर गणना")):
            scores=[int(r[1]) for r in responses]; total=sum(scores)
            if total<=8: lv,bx=T("LOW RISK","कम जोखिम"),"alert-success"
            elif total<=12: lv,bx=T("MODERATE RISK","मध्यम जोखिम"),"alert-warning"
            else: lv,bx=T("HIGH RISK","उच्च जोखिम"),"alert-danger"
            save_ppd_log(st.session_state["user_id"],total,lv)
            st.markdown(f'<div class="{bx}"><b>EPDS: {total}/30 — {lv}</b></div>', unsafe_allow_html=True)
            if total>12: st.markdown(f'<div class="alert-danger">{T("⚠️ Seek professional help. Call 104.","⚠️ पेशेवर मदद लें। 104 पर कॉल करें।")}</div>', unsafe_allow_html=True)


# ──────────── KICK COUNTER ────────────
elif page_key == "kick":
    st.markdown(f'<div class="section-header">👣 {T("Baby Kick Counter","शिशु किक काउंटर")}</div>', unsafe_allow_html=True)
    if need_user(): pass
    else:
        user_card()
        st.markdown(f'<div class="alert-info">{T("From week 28: Count 10 movements in 2 hours. Less = see doctor.","सप्ताह 28 से: 2 घंटे में 10 हलचल गिनें। कम हो तो डॉक्टर से मिलें।")}</div>', unsafe_allow_html=True)
        c1,c2,c3=st.columns([2,1,1])
        with c1:
            st.markdown(f'<div class="metric-card"><h3>👶 {st.session_state["kick_count"]}</h3><div>{T("Kicks This Session","इस सत्र में किक")}</div></div>', unsafe_allow_html=True)
        with c2:
            if st.button("👣 Kick!",use_container_width=True):
                st.session_state["kick_count"]+=1
                if not st.session_state["kick_start"]: st.session_state["kick_start"]=datetime.now()
                st.rerun()
        with c3:
            if st.button("🔄 Reset",use_container_width=True):
                st.session_state["kick_count"]=0; st.session_state["kick_start"]=None; st.rerun()
        if st.session_state["kick_start"]:
            mins=int((datetime.now()-st.session_state["kick_start"]).total_seconds()//60)
            st.markdown(f'<div class="gov-card"><b>⏱ {T("Duration","अवधि")}:</b> {mins} {T("minutes","मिनट")}</div>', unsafe_allow_html=True)
        if st.session_state["kick_count"]>0:
            if st.button(T("💾 Save Session","💾 सत्र सहेजें")):
                mins=int((datetime.now()-st.session_state["kick_start"]).total_seconds()//60) if st.session_state["kick_start"] else 0
                save_kick_log(st.session_state["user_id"],st.session_state["kick_count"],max(1,mins))
                kc=st.session_state["kick_count"]
                if kc>=10: st.markdown(f'<div class="alert-success">{T("Great! 10+ movements 🎉","बहुत अच्छा! 10+ हलचल 🎉")}</div>', unsafe_allow_html=True)
                elif kc>=5: st.markdown(f'<div class="alert-warning">{T("Some movement. Keep monitoring.","कुछ हलचल। निगरानी जारी रखें।")}</div>', unsafe_allow_html=True)
                else: st.markdown(f'<div class="alert-danger">{T("Low movement. Contact doctor if persists.","कम हलचल। जारी रहे तो डॉक्टर से संपर्क करें।")}</div>', unsafe_allow_html=True)
                st.session_state["kick_count"]=0; st.session_state["kick_start"]=None
        # Recent logs
        conn=get_conn()
        kdf=pd.read_sql_query("SELECT log_date,log_time,kick_count,duration_minutes FROM kick_logs WHERE user_id=? ORDER BY id DESC LIMIT 10",conn,params=(st.session_state["user_id"],))
        conn.close()
        if not kdf.empty:
            st.markdown(f"##### {T('Recent Sessions','हाल के सत्र')}")
            st.dataframe(kdf,use_container_width=True,hide_index=True)


# ──────────── EMERGENCY ────────────
elif page_key == "emergency":
    st.markdown(f'<div class="section-header">🆘 {T("Emergency & Warning Signs","आपातकालीन और चेतावनी संकेत")}</div>', unsafe_allow_html=True)
    st.markdown('<div class="alert-danger"><b>🚨 CALL 108 IMMEDIATELY</b></div>', unsafe_allow_html=True)
    c1,c2=st.columns(2)
    with c1:
        st.markdown(f"""<div class="gov-card"><h4>🔴 {T("During Pregnancy","गर्भावस्था में")}</h4><ul>
        <li>{T("Heavy vaginal bleeding","भारी योनि रक्तस्राव")}</li>
        <li>{T("Severe headache + blurred vision","तेज सिरदर्द + धुंधली दृष्टि")}</li>
        <li>{T("High fever >101°F","तेज बुखार >101°F")}</li>
        <li>{T("Severe abdominal pain","गंभीर पेट दर्द")}</li>
        <li>{T("Sudden swelling face/hands","अचानक चेहरे/हाथों में सूजन")}</li>
        <li>{T("Convulsions","दौरे")}</li>
        <li>{T("Water breaking <37 weeks","37 सप्ताह से पहले पानी टूटना")}</li>
        <li>{T("Baby not moving >12 hours","12 घंटे से अधिक शिशु न हिले")}</li></ul></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="gov-card"><h4>🔴 {T("After Delivery","प्रसव बाद")}</h4><ul>
        <li>{T("Heavy bleeding","भारी रक्तस्राव")}</li>
        <li>{T("Fever >100.4°F","बुखार >100.4°F")}</li>
        <li>{T("Foul-smelling discharge","दुर्गंधयुक्त स्राव")}</li>
        <li>{T("Severe headache/vision changes","तेज सिरदर्द/दृष्टि बदलाव")}</li>
        <li>{T("Leg pain/swelling/redness","पैर दर्द/सूजन/लालिमा")}</li>
        <li>{T("Difficulty breathing","साँस लेने में कठिनाई")}</li>
        <li>{T("Thoughts of self-harm","खुद को नुकसान का विचार")}</li>
        <li>{T("Breast infection signs","स्तन संक्रमण के संकेत")}</li></ul></div>""", unsafe_allow_html=True)
    st.markdown(f"""<div class="gov-card"><h4>📞 {T("Helplines","हेल्पलाइन")}</h4>
    <p>🚑 {T("Emergency","आपातकालीन")}: <b>108</b> | 📞 {T("Health","स्वास्थ्य")}: <b>104</b> | 👩 {T("Women","महिला")}: <b>181</b> | 🧠 {T("Mental Health","मानसिक स्वास्थ्य")}: <b>9152987821</b></p></div>""", unsafe_allow_html=True)


# ──────────── DASHBOARD ────────────
elif page_key == "dashboard":
    st.markdown(f'<div class="section-header">{T("Dashboard & Analytics","डैशबोर्ड और एनालिटिक्स")}</div>', unsafe_allow_html=True)
    udf=get_users_df(); tu,tl,hr=get_counts()
    c1,c2,c3,c4=st.columns(4)
    with c1: st.markdown(f'<div class="metric-card"><h3>{tu}</h3><div>{T("Beneficiaries","लाभार्थी")}</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="metric-card"><h3>{tl}</h3><div>{T("Health Logs","स्वास्थ्य लॉग")}</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="metric-card"><h3>{hr}</h3><div>{T("High Risk","उच्च जोखिम")}</div></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="metric-card"><h3>{udf["state"].nunique() if not udf.empty else 0}</h3><div>{T("States","राज्य")}</div></div>', unsafe_allow_html=True)
    if not udf.empty:
        t1,t2,t3=st.tabs([T("📋 List","📋 सूची"),T("📈 Charts","📈 चार्ट"),T("📤 Export","📤 निर्यात")])
        with t1: st.dataframe(udf,use_container_width=True,hide_index=True)
        with t2:
            cc1,cc2=st.columns(2)
            with cc1:
                if "state" in udf.columns:
                    sc=udf["state"].value_counts().reset_index(); sc.columns=["State","Count"]
                    st.plotly_chart(px.bar(sc,x="State",y="Count",title=T("By State","राज्य अनुसार"),color="Count"),use_container_width=True)
            with cc2:
                if "trimester" in udf.columns:
                    tc=udf["trimester"].value_counts().reset_index(); tc.columns=["Trimester","Count"]
                    st.plotly_chart(px.pie(tc,names="Trimester",values="Count",title=T("Stage Distribution","स्थिति वितरण")),use_container_width=True)
            cc3,cc4=st.columns(2)
            with cc3:
                if "age" in udf.columns: st.plotly_chart(px.histogram(udf,x="age",nbins=15,title=T("Age Distribution","उम्र वितरण")),use_container_width=True)
            with cc4:
                if "bmi" in udf.columns: st.plotly_chart(px.histogram(udf,x="bmi",nbins=15,title=T("BMI Distribution","BMI वितरण")),use_container_width=True)
            conn=get_conn(); rdf=pd.read_sql_query("SELECT risk_level,COUNT(*) as cnt FROM risk_logs GROUP BY risk_level",conn); conn.close()
            if not rdf.empty: st.plotly_chart(px.pie(rdf,names="risk_level",values="cnt",title=T("Risk Distribution","जोखिम वितरण"),color="risk_level",color_discrete_map={"LOW RISK":"#12b76a","MEDIUM RISK":"#f79009","HIGH RISK":"#d92d20"}),use_container_width=True)
        with t3:
            csv=udf.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download CSV",csv,"beneficiaries.csv","text/csv")
    else:
        st.info(T("No data yet. Register beneficiaries.","अभी डेटा नहीं। लाभार्थी पंजीकरण करें।"))


# ──────────── ABOUT ────────────
elif page_key == "about":
    st.markdown(f"""<div class="hero-banner"><div class="hero-title">{T("MaternalCare India","मातृ-देखभाल भारत")}</div>
    <div class="hero-subtitle">{T("AI-powered platform to reduce maternal mortality in rural India.","ग्रामीण भारत में मातृ मृत्यु दर कम करने के लिए AI मंच।")}</div></div>""", unsafe_allow_html=True)
    st.markdown(f"""<div class="gov-card"><h4>🛠️ {T("Tech Stack","तकनीक")}</h4><ul>
    <li><b>Frontend:</b> Streamlit + Custom CSS</li><li><b>Database:</b> SQLite</li>
    <li><b>ML:</b> scikit-learn RandomForest</li><li><b>Charts:</b> Plotly</li>
    <li><b>Video:</b> YouTube iframe</li><li><b>Email:</b> SMTP Gmail</li></ul></div>""", unsafe_allow_html=True)
    st.markdown(f'<div class="section-header-orange">👥 {T("Team","टीम")}</div>', unsafe_allow_html=True)
    team=[("👩‍💻","Member 1",T("Team Lead & ML","टीम लीड और ML"),T("Risk model, architecture","जोखिम मॉडल, वास्तुकला")),
          ("👨‍💻","Member 2",T("Full-Stack Dev","फुल-स्टैक डेव"),T("Registration, trackers, DB","पंजीकरण, ट्रैकर, DB")),
          ("👩‍🎨","Member 3",T("UI/UX & Wellness","UI/UX और कल्याण"),T("Baby dev, yoga, UI design","शिशु विकास, योग, UI डिज़ाइन")),
          ("👨‍⚕️","Member 4",T("Health & Policy","स्वास्थ्य और नीति"),T("Nutrition, govt schemes, PPD","पोषण, सरकारी योजनाएँ, PPD"))]
    cols=st.columns(4)
    for col,(e,n,r,w) in zip(cols,team):
        with col: st.markdown(f'<div class="team-card"><div class="emoji">{e}</div><h4>{n}</h4><div class="role">{r}</div><p>{w}</p></div>', unsafe_allow_html=True)
    st.markdown(f"""<div class="gov-card"><h4>🚀 {T("Future Scope","भविष्य की संभावनाएँ")}</h4><ul>
    <li>{T("Multi-language (Tamil, Bengali, Marathi)","बहु-भाषा (तमिल, बंगाली, मराठी)")}</li>
    <li>{T("WhatsApp/SMS integration","व्हाट्सएप/SMS एकीकरण")}</li>
    <li>{T("Wearable device integration","पहनने योग्य उपकरण एकीकरण")}</li>
    <li>{T("Telemedicine consultation","टेलीमेडिसिन परामर्श")}</li>
    <li>{T("Mobile app (Flutter/React Native)","मोबाइल ऐप (Flutter/React Native)")}</li>
    <li>{T("ASHA worker dashboard","ASHA कार्यकर्ता डैशबोर्ड")}</li></ul></div>""", unsafe_allow_html=True)


# ═══════════════════════════════════════
# FOOTER
# ═══════════════════════════════════════
st.markdown(f"""<div class="gov-footer">
<div><b>{T("MaternalCare India","मातृ-देखभाल भारत")}</b></div>
<div>{T("Ministry of Health & Family Welfare • Government of India • © 2025","स्वास्थ्य एवं परिवार कल्याण मंत्रालय • भारत सरकार • © 2025")}</div>
<div class="footer-subtext">{T("Final Year Project • Computer Science & Engineering","फाइनल ईयर प्रोजेक्ट • कंप्यूटर साइंस")}</div>
</div>""", unsafe_allow_html=True)