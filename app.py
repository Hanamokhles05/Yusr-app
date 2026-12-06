import streamlit as st
import time
import random
import streamlit.components.v1 as components
import re

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="يُسر | مساعد الملعب الذكي",
    page_icon="♿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Global CSS (RTL + Custom Theme) ───────────────────────────────────────────
st.markdown("""
<style>
/* ---- RTL base ---- */
html, body, [class*="css"], .stApp {
    direction: rtl;
    font-family: 'Segoe UI', 'Noto Sans Arabic', Arial, sans-serif;
}
h1, h2, h3, h4, h5, h6, p, label, div, span, li {
    direction: rtl;
    text-align: right;
}
/* ---- Sidebar ---- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a2744 0%, #1a3f6f 100%);
    color: white;
}
[data-testid="stSidebar"] * { color: white !important; }
[data-testid="stSidebar"] .stRadio label { font-size: 1.05rem; }

/* ---- Top brand bar ---- */
.brand-bar {
    background: linear-gradient(90deg, #0a2744 0%, #1a6b3c 100%);
    padding: 18px 28px;
    border-radius: 12px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 14px;
}
.brand-bar h1 { color: #ffffff; margin: 0; font-size: 2rem; }
.brand-bar p  { color: #c8e6fa; margin: 0; font-size: 0.95rem; }

/* ---- Metric cards ---- */
.metric-card {
    background: #f7f9fc;
    border: 1px solid #dde4ef;
    border-radius: 12px;
    padding: 20px 16px;
    text-align: center;
}
.metric-card .num { font-size: 2.2rem; font-weight: 700; color: #0a2744; }
.metric-card .lbl { font-size: 0.85rem; color: #57606a; margin-top: 4px; }

/* ---- Facility card ---- */
.fac-card {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 12px;
    display: flex;
    align-items: flex-start;
    gap: 14px;
}
.fac-icon { font-size: 2rem; min-width: 42px; text-align: center; }
.fac-info h4 { margin: 0 0 4px; color: #0a2744; font-size: 1rem; }
.fac-info p  { margin: 0; color: #57606a; font-size: 0.88rem; line-height: 1.5; }
.fac-badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-top: 6px;
}
.badge-green  { background: #d1fae5; color: #065f46; }
.badge-yellow { background: #fef9c3; color: #854d0e; }
.badge-red    { background: #fee2e2; color: #991b1b; }

/* ---- Alert box ---- */
.alert-box {
    border-radius: 10px;
    padding: 14px 18px;
    margin-bottom: 12px;
    font-size: 0.93rem;
    line-height: 1.6;
}
.alert-info    { background: #eff6ff; border-right: 4px solid #3b82f6; color: #1e40af; }
.alert-warn    { background: #fffbeb; border-right: 4px solid #f59e0b; color: #92400e; }
.alert-success { background: #f0fdf4; border-right: 4px solid #22c55e; color: #14532d; }

/* ---- Crowd dot legend ---- */
.dot { width:14px; height:14px; border-radius:50%; display:inline-block; margin-left:6px; }
.dot-green  { background:#22c55e; }
.dot-yellow { background:#f59e0b; }
.dot-red    { background:#ef4444; }

/* ---- Step nav ---- */
.step-row {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    margin-bottom: 10px;
    direction: rtl;
}
.step-num {
    background: #0a2744;
    color: white;
    border-radius: 50%;
    min-width: 30px;
    height: 30px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 0.9rem;
}
.step-text { padding-top: 4px; font-size: 0.95rem; color: #1f2328; }

/* ---- Hide default streamlit branding ---- */
#MainMenu, footer { visibility: hidden; }

/* ---- Buttons ---- */
.stButton > button {
    border-radius: 8px;
    font-size: 1rem;
    font-weight: 600;
    background: #0a2744;
    color: white;
    border: none;
    padding: 10px 24px;
    width: 100%;
    transition: background 0.2s;
}
.stButton > button:hover { background: #1a3f6f; }

/* ---- Input fields ---- */
.stSelectbox label, .stTextInput label, .stRadio label { font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ─── Session State defaults ─────────────────────────────────────────────────────
defaults = {
    "disability_type": "حركية (كرسي متحرك)",
    "seat_number": "B-14",
    "nav_active": False,
    "nav_destination": "",
    "nav_steps": [],
    "crowd_data": {},
    "last_refresh": 0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─── Fake Data Generators ───────────────────────────────────────────────────────
ZONES = ["بوابة A", "بوابة B", "بوابة C", "بوابة D",
         "منطقة VIP", "الجناح الشمالي", "الجناح الجنوبي"]

def gen_crowd():
    """Generate simulated real-time crowd density per zone."""
    return {z: random.choice(["منخفض", "منخفض", "متوسط", "مرتفع"])
            for z in ZONES}

def crowd_color(level):
    return {"منخفض": "badge-green", "متوسط": "badge-yellow", "مرتفع": "badge-red"}[level]

def crowd_dot(level):
    return {"منخفض": "dot-green", "متوسط": "dot-yellow", "مرتفع": "dot-red"}[level]

FACILITIES = [
    {"icon": "🚽", "name": "دورة مياه ذوي الإعاقة - قطاع A",
     "desc": "الطابق الأرضي، بجانب بوابة A2 — مجهزة بمسارات للكراسي المتحركة",
     "status": "متاحة", "badge": "badge-green"},
    {"icon": "🚽", "name": "دورة مياه ذوي الإعاقة - قطاع C",
     "desc": "الطابق الأرضي، بجانب بوابة C1 — مساحة واسعة + إضاءة حسية",
     "status": "مشغولة", "badge": "badge-yellow"},
    {"icon": "🍔", "name": "منفذ غذائي - الممر الغربي",
     "desc": "وجبات خفيفة ومشروبات — مستوى مناسب للكراسي المتحركة",
     "status": "متاح", "badge": "badge-green"},
    {"icon": "🍔", "name": "منفذ غذائي - الممر الشرقي",
     "desc": "وجبات رئيسية — الطابق الثاني (يوجد مصعد معتمد)",
     "status": "مكتظ", "badge": "badge-red"},
    {"icon": "🧠", "name": "الغرفة الحسية",
     "desc": "بوابة B3 — مساحة هادئة لذوي الحساسية الحسية، تقنين الدخول 8 أشخاص",
     "status": "متاحة (3/8)", "badge": "badge-green"},
    {"icon": "🅿️", "name": "موقف ذوي الإعاقة",
     "desc": "P1 — 24 موقفاً، متصل بمسار مظلل مباشرة إلى البوابة A",
     "status": "متاح (12/24)", "badge": "badge-green"},
    {"icon": "🏥", "name": "نقطة الإسعاف والدعم",
     "desc": "وسط الملعب، المنطقة 7 — طاقم طبي وعربات نقل متاحة",
     "status": "متاحة", "badge": "badge-green"},
]

NAV_ROUTES = {
    "بوابة A": [
        "🚗 اتجه نحو موقف P1 المخصص لذوي الإعاقة",
        "♿ استخدم المسار المظلل المتصل مباشرة بالبوابة A",
        "🔵 اتبع اللافتات الزرقاء حتى تصل إلى نقطة التحقق A1",
        "🎟️ قدّم التذكرة الرقمية للماسح الضوئي",
        "✅ أنت الآن داخل الملعب — مقعدك في القطاع B",
    ],
    "دورة مياه ذوي الإعاقة - قطاع A": [
        "🗺️ من مقعدك في القطاع B، توجه يساراً نحو الممر الرئيسي",
        "⬇️ استخدم المنحدر (رمب) عند نهاية الصف 14",
        "↩️ انعطف يميناً باتجاه بوابة A2",
        "🚽 ستجد دورة المياه على يسارك بعد 20 متراً",
        "✅ الوصول المقدر: 3 دقائق",
    ],
    "منفذ غذائي - الممر الغربي": [
        "🗺️ من مقعدك، توجه نحو الممر الغربي",
        "↩️ اتبع علامات 'المنافذ الغذائية' باللون الأخضر",
        "♿ المنفذ يقع على مستوى الأرضية — لا حاجة لمصعد",
        "🍔 الطلب ممكن عبر التطبيق مع خيار التوصيل للمقعد",
        "✅ الوصول المقدر: 4 دقائق",
    ],
    "الغرفة الحسية": [
        "🗺️ توجه نحو الجناح الشمالي من مقعدك",
        "🔵 اتبع اللافتات البنفسجية 'مساحة الهدوء'",
        "🚪 بوابة B3 — أبلغ الموظف برغبتك في الدخول",
        "🧠 الطاقة الاستيعابية الحالية: 3 من 8 — مكان متاح",
        "✅ الوصول المقدر: 5 دقائق",
    ],
}


def ai_respond(msg: str) -> str:
    msg_l = msg.strip()
    crowd = st.session_state.get("crowd_data", {})
    current_seat = st.session_state.get("seat_number", "B-14").strip() or "B-14"

    if any(k in msg_l for k in ["دورة مياه", "حمام", "توالت"]):
        return (
            "🚽 **أقرب دورة مياه لذوي الإعاقة:**\n\n"
            f"**دورة مياه قطاع A** — الأقرب لمقعدك {current_seat}\n"
            "- الطابق الأرضي، بجانب بوابة A2\n"
            "- مجهزة بمسارات للكراسي المتحركة\n"
            "- **الحالة: متاحة ✅**\n\n"
            "🗺️ **المسار:** توجه يساراً من مقعدك → استخدم الرمب → انعطف عند بوابة A2\n"
            "⏱️ الوصول المقدر: 3 دقائق"
        )
    elif any(k in msg_l for k in ["بوابة A", "بوابة أ", "gate a"]):
        level = crowd.get("بوابة A", "منخفض")
        emoji = {"منخفض": "🟢", "متوسط": "🟡", "مرتفع": "🔴"}.get(level, "🟢")
        return (
            f"📍 **مستوى الازدحام عند بوابة A:**\n\n"
            f"{emoji} **{level}** حالياً\n\n"
            + ("✅ المسار مريح وآمن للتنقل بكرسي متحرك." if level == "منخفض" else
               "⚠️ يُنصح بالانتظار قليلاً أو استخدام البوابة B كبديل." if level == "متوسط" else
               "🔴 يُنصح بتجنب هذه البوابة والتوجه إلى البوابة C حالياً.")
        )
    elif any(k in msg_l for k in ["مقعد", current_seat.lower(), current_seat.upper(), "كيف أصل", "وصول"]):
        sector = current_seat.split("-")[0].upper() if "-" in current_seat else current_seat[0].upper()
        return (
            f"🎟️ **الوصول إلى مقعدك {current_seat}:**\n\n"
            "1. ♿ ادخل من البوابة A — مناسبة للكراسي المتحركة\n"
            f"2. ↩️ اتجه نحو القطاع {sector}\n"
            "3. 🔵 اتبع علامات الصفوف الزرقاء\n"
            "4. ⬇️ المقعد في الصف الأول — لا حاجة لمصعد\n\n"
            "⏱️ الوصول المقدر: 5 دقائق\n"
            "📌 يمكنك تفعيل الإرشاد المفصل من تبويب **الإرشاد الذكي**"
        )
    elif any(k in msg_l for k in ["غرفة حسية", "هادئ", "حسية", "sensory"]):
        return (
            "🧠 **الغرفة الحسية:**\n\n"
            "- 📍 الموقع: بوابة B3\n"
            "- 👥 الطاقة الاستيعابية: 3/8 مشغولة (5 أماكن متاحة)\n"
            "- **الحالة: متاحة ✅**\n\n"
            "🔇 المساحة هادئة ومنخفضة الإضاءة — مناسبة لذوي الحساسية الحسية\n"
            "🗺️ **المسار:** توجه للجناح الشمالي → اتبع العلامات البنفسجية → بوابة B3"
        )
    elif any(k in msg_l for k in ["طعام", "أكل", "منفذ غذائي", "وجبة", "food"]):
        return (
            "🍔 **المنافذ الغذائية المناسبة لك:**\n\n"
            "**✅ منفذ الممر الغربي (مُوصى به)**\n"
            "- مستوى أرضي — مناسب للكراسي المتحركة\n"
            "- **الحالة: متاح حالياً**\n\n"
            "⚠️ **منفذ الممر الشرقي**\n"
            "- الطابق الثاني (يوجد مصعد معتمد)\n"
            "- **الحالة: مكتظ حالياً — غير مُوصى به**\n\n"
            "💡 **نصيحة:** يمكنك الطلب عبر التطبيق مع خيار التوصيل لمقعدك!"
        )
    elif any(k in msg_l for k in ["مساعدة", "دعم", "موظف", "help"]):
        return (
            "🆘 **طلب مساعدة فورية:**\n\n"
            "يمكنني إرسال طلب مساعدة فوري لفريق الدعم.\n\n"
            "📞 **خط الدعم المباشر:** 8008 XXX\n"
            "👷 **أقرب نقطة دعم:** نقطة الإسعاف — المنطقة 7 (وسط الملعب)\n\n"
            "⚡ متوسط وقت الاستجابة: أقل من 3 دقائق\n"
            "هل تريد إرسال طلب مساعدة الآن؟"
        )
    else:
        return (
            "شكراً لسؤالك! 🤝\n\n"
            "يمكنني مساعدتك في:\n"
            "- 🚽 إيجاد أقرب دورة مياه لذوي الإعاقة\n"
            "- 🍔 المنافذ الغذائية المناسبة\n"
            "- 🧭 الوصول إلى مقعدك أو البوابات\n"
            "- 🧠 الغرفة الحسية\n"
            "- 📊 مستوى الازدحام في أي منطقة\n"
            "- 🆘 طلب مساعدة فورية\n\n"
            "كن أكثر تحديداً وسأرشدك فوراً! 😊"
        )
def speak_arabic_button(text: str):
    # Clean markdown symbols (*, #, emojis) so the voice reads smoothly
    import re
    clean_text = re.sub(r'[*#`_\-•✅⚠️🟢🟡🔴📍🚽🍔🧠🆘🗺️⏱️🎟️♿👁️👂🤝😊]', '', text)
    clean_text = clean_text.replace('\n', ' ').replace('"', '\\"').replace("'", "\\'")
    
    components.html(f"""
        <button onclick="speak()" style="
            background-color: #1a6b3c;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 8px;
            cursor: pointer;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-weight: bold;
            font-size: 14px;
            direction: rtl;
        ">🔊 استمع للرد صوتياً</button>
        <button onclick="window.speechSynthesis.cancel()" style="
            background-color: #fee2e2;
            color: #991b1b;
            border: none;
            padding: 8px 12px;
            border-radius: 8px;
            cursor: pointer;
            font-weight: bold;
            font-size: 14px;
            margin-right: 6px;
        ">⏹️ إيقاف</button>
        <script>
            function speak() {{
                window.speechSynthesis.cancel();
                const msg = new SpeechSynthesisUtterance("{clean_text}");
                msg.lang = 'ar-SA';
                msg.rate = 0.95;
                window.speechSynthesis.speak(msg);
            }}
        </script>
    """, height=48)

# ─── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ♿ إعدادات المستخدم")
    st.markdown("---")

    name = st.text_input("👤 الاسم", value="خالد السلمان")
    disability = st.selectbox(
        "نوع الإعاقة",
        ["حركية (كرسي متحرك)", "بصرية (جزئية)", "سمعية", "حركية + بصرية", "حسية"],
        index=3,
    )
    st.session_state["disability_type"] = disability

    seat = st.text_input("🎟️ رقم المقعد / القطاع", value=st.session_state["seat_number"])
    st.session_state["seat_number"] = seat

    st.markdown("---")
    st.markdown("### 🔔 تنبيهات فورية")
    notif_crowd = st.toggle("تنبيهات الازدحام", value=True)
    notif_match = st.toggle("تحديثات المباراة", value=True)
    notif_access = st.toggle("إشعارات المرافق", value=True)

    st.markdown("---")
    st.markdown("### 🌐 اللغة / Language")
    lang = st.radio("", ["العربية 🇸🇦", "English 🇬🇧"], index=0, label_visibility="collapsed")

    st.markdown("---")
    st.markdown(
        "<div style='font-size:0.75rem; color:#94a3b8; text-align:center;'>يُسر v1.0 · ملعب أرامكو</div>",
        unsafe_allow_html=True,
    )

# ─── Brand Header ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="brand-bar">
  <div>
    <h1>♿ يُسر</h1>
    <p>مساعدك الذكي في ملعب أرامكو | The Aramco Stadium AI Accessibility Assistant</p>
  </div>
</div>
""", unsafe_allow_html=True)

# Live match status strip
col_m1, col_m2, col_m3, col_m4 = st.columns(4)
with col_m1:
    st.markdown("""<div class="metric-card">
        <div class="num">🟢 مباشر</div>
        <div class="lbl">حالة المباراة</div>
    </div>""", unsafe_allow_html=True)
with col_m2:
    st.markdown("""<div class="metric-card">
        <div class="num">62'</div>
        <div class="lbl">الدقيقة</div>
    </div>""", unsafe_allow_html=True)
with col_m3:
    st.markdown("""<div class="metric-card">
        <div class="num">1 - 2</div>
        <div class="lbl">النتيجة (الهلال - الاتحاد)</div>
    </div>""", unsafe_allow_html=True)
with col_m4:
    st.markdown("""<div class="metric-card">
        <div class="num">24,318</div>
        <div class="lbl">عدد الحضور</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "🧭 الإرشاد الذكي",
    "📍 خريطة الازدحام",
    "🏟️ المرافق",
    "🤖 المساعد الذكي",
])

# ════════════════════════════════════════════════════════
# TAB 1 — Smart Navigation
# ════════════════════════════════════════════════════════
with tab1:
    st.markdown("### 🧭 الإرشاد الذكي المخصص")

    disability_icons = {
        "حركية (كرسي متحرك)": "♿",
        "بصرية (جزئية)": "👁️",
        "سمعية": "👂",
        "حركية + بصرية": "♿👁️",
        "حسية": "🧠",
    }
    icon = disability_icons.get(st.session_state["disability_type"], "♿")
    st.markdown(f"""
    <div class="alert-info alert-box">
      {icon} مرحباً <strong>{name}</strong> — مقعدك: <strong>{st.session_state['seat_number']}</strong><br>
      ملف الوصول: <strong>{st.session_state['disability_type']}</strong><br>
      المسارات والإرشادات محسوبة بناءً على احتياجاتك تلقائياً.
    </div>
    """, unsafe_allow_html=True)

    dest = st.selectbox(
        "📍 اختر وجهتك",
        list(NAV_ROUTES.keys()),
        key="dest_select",
    )

    if st.button("🚀 ابدأ الإرشاد الآن"):
        st.session_state["nav_active"] = True
        st.session_state["nav_destination"] = dest
        st.session_state["nav_steps"] = NAV_ROUTES[dest]

    if st.session_state["nav_active"] and st.session_state["nav_steps"]:
        st.markdown(f"""
        <div class="alert-success alert-box">
          🗺️ مسار الوصول إلى: <strong>{st.session_state['nav_destination']}</strong>
        </div>
        """, unsafe_allow_html=True)

        for i, step in enumerate(st.session_state["nav_steps"], 1):
            st.markdown(f"""
            <div class="step-row">
              <div class="step-num">{i}</div>
              <div class="step-text">{step}</div>
            </div>
            """, unsafe_allow_html=True)

        tips = []
        d = st.session_state["disability_type"]
        if "بصري" in d or "بصرية" in d:
            tips.append("👁️ <b>تلميح بصري:</b> يمكنك تفعيل الوضع المكبّر والقراءة الصوتية من الإعدادات.")
        if "حركي" in d or "كرسي" in d:
            tips.append("♿ <b>تلميح حركي:</b> جميع المسارات المقترحة خالية من الدرجات — منحدرات معتمدة ISO.")
        if "سمعي" in d or "سمعية" in d:
            tips.append("👂 <b>تلميح سمعي:</b> التنبيهات ستظهر مرئياً على الشاشة وباهتزاز الجهاز.")
        if "حسي" in d or "حسية" in d:
            tips.append("🧠 <b>تلميح حسي:</b> الغرفة الحسية متاحة في بوابة B3 — هادئة ومنخفضة الإضاءة.")

        if tips:
            st.markdown("<br>", unsafe_allow_html=True)
            for t in tips:
                st.markdown(f'<div class="alert-warn alert-box">{t}</div>', unsafe_allow_html=True)

        if st.button("✅ وصلت — إنهاء الإرشاد"):
            st.session_state["nav_active"] = False
            st.success("رائع! نتمنى لك تجربة رياضية ممتعة 🎉")

# ════════════════════════════════════════════════════════
# TAB 2 — Crowd Map
# ════════════════════════════════════════════════════════
with tab2:
    st.markdown("### 📍 خريطة الازدحام الفوري")

    colr1, colr2 = st.columns([3, 1])
    with colr2:
        if st.button("🔄 تحديث البيانات"):
            st.session_state["crowd_data"] = gen_crowd()
            st.session_state["last_refresh"] = time.time()

    if not st.session_state["crowd_data"]:
        st.session_state["crowd_data"] = gen_crowd()

    crowd = st.session_state["crowd_data"]

    with colr1:
        st.markdown("**مستوى الكثافة في الوقت الفعلي:**")
        st.markdown("""
        <span><span class="dot dot-green"></span> منخفض — مريح للتنقل</span>  
        <span><span class="dot dot-yellow"></span> متوسط — توخ الحذر</span>  
        <span><span class="dot dot-red"></span> مرتفع — يُنصح بتجنبه</span>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    zone_cols = st.columns(3)
    for idx, (zone, level) in enumerate(crowd.items()):
        badge_cls = crowd_color(level)
        dot_cls = crowd_dot(level)
        with zone_cols[idx % 3]:
            st.markdown(f"""
            <div class="metric-card" style="margin-bottom:12px;">
              <div style="font-size:1.5rem;">🏟️</div>
              <div style="font-weight:700; color:#0a2744; margin:6px 0 4px;">{zone}</div>
              <span class="fac-badge {badge_cls}">
                <span class="dot {dot_cls}"></span> {level}
              </span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    crowded = [z for z, l in crowd.items() if l == "مرتفع"]
    free    = [z for z, l in crowd.items() if l == "منخفض"]

    if crowded:
        st.markdown(f"""
        <div class="alert-warn alert-box">
          ⚠️ <b>مناطق مكتظة حالياً:</b> {', '.join(crowded)}<br>
          يُنصح بتجنب هذه المناطق والتوجه عبر المسارات البديلة.
        </div>
        """, unsafe_allow_html=True)

    if free:
        st.markdown(f"""
        <div class="alert-success alert-box">
          ✅ <b>مسارات مفضلة ومريحة:</b> {', '.join(free)}<br>
          هذه المناطق مناسبة للتنقل بكرسي متحرك أو بشكل مستقل.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("#### 🗺️ مخطط الملعب التقريبي")
    zone_colors = {
        "منخفض":  "#22c55e",
        "متوسط":  "#f59e0b",
        "مرتفع":  "#ef4444",
    }
    svg_zones = {
        "بوابة A":       (100, 220),
        "بوابة B":       (280, 80),
        "بوابة C":       (460, 220),
        "بوابة D":       (280, 360),
        "منطقة VIP":    (280, 220),
        "الجناح الشمالي": (170, 150),
        "الجناح الجنوبي": (390, 150),
    }
    circles_svg = ""
    labels_svg = ""
    for zone, (cx, cy) in svg_zones.items():
        level = crowd.get(zone, "منخفض")
        col   = zone_colors[level]
        circles_svg += f'<circle cx="{cx}" cy="{cy}" r="34" fill="{col}" opacity="0.75" stroke="#fff" stroke-width="2"/>'
        short = zone[:5]
        labels_svg  += f'<text x="{cx}" y="{cy+5}" text-anchor="middle" font-size="10" fill="white" font-weight="bold">{short}</text>'

    stadium_svg = f"""
    <svg viewBox="0 0 560 450" width="100%" style="max-width:560px; border-radius:12px; border:1px solid #e5e7eb; background:#f7f9fc; display:block; margin:auto;">
      <!-- field -->
      <ellipse cx="280" cy="225" rx="140" ry="100" fill="#2d8a4e" opacity="0.3"/>
      <ellipse cx="280" cy="225" rx="140" ry="100" fill="none" stroke="#2d8a4e" stroke-width="2"/>
      <text x="280" y="230" text-anchor="middle" font-size="13" fill="#1a3f6f" font-weight="bold">الملعب</text>
      {circles_svg}
      {labels_svg}
      <!-- title -->
      <text x="280" y="430" text-anchor="middle" font-size="12" fill="#57606a">ملعب أرامكو — الخبر</text>
    </svg>
    """
    st.markdown(stadium_svg, unsafe_allow_html=True)

# ════════════════════════════════════════════════════════
# TAB 3 — Facilities
# ════════════════════════════════════════════════════════
with tab3:
    st.markdown("### 🏟️ المرافق المخصصة لذوي الإعاقة")

    filter_type = st.selectbox(
        "🔍 فلتر حسب النوع",
        ["الكل", "دورات المياه", "منافذ غذائية", "الغرفة الحسية", "مواقف السيارات", "الإسعاف"],
    )

    keyword_map = {
        "دورات المياه":    "دورة مياه",
        "منافذ غذائية":   "منفذ غذائي",
        "الغرفة الحسية":  "الغرفة الحسية",
        "مواقف السيارات": "موقف",
        "الإسعاف":        "الإسعاف",
    }

    for fac in FACILITIES:
        show = True
        if filter_type != "الكل":
            kw = keyword_map.get(filter_type, "")
            show = kw.lower() in fac["name"].lower()
        if show:
            st.markdown(f"""
            <div class="fac-card">
              <div class="fac-icon">{fac['icon']}</div>
              <div class="fac-info">
                <h4>{fac['name']}</h4>
                <p>{fac['desc']}</p>
                <span class="fac-badge {fac['badge']}">{fac['status']}</span>
              </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="alert-info alert-box">
      📞 <b>خط دعم ذوي الإعاقة:</b> تواصل مع فريق الدعم عبر زر الاستدعاء الفوري أو على الرقم
      <strong>8008 XXX</strong> — متاح طوال فترة المباراة.
    </div>
    """, unsafe_allow_html=True)

# ════════════════════════════════════════════════════════
# TAB 4 — AI Chat Assistant
# ════════════════════════════════════════════════════════
with tab4:
    st.markdown("### 🤖 المساعد الذكي — اسأل يُسر")

    if "messages" not in st.session_state:
        st.session_state["messages"] = [
            {
                "role": "assistant",
                "content": f"مرحباً {name}! 👋 أنا يُسر، مساعدك الذكي في ملعب أرامكو.\n\n"
                           "يمكنني مساعدتك في:\n"
                           "- 🧭 إيجاد أقرب دورة مياه أو منفذ غذائي مناسب\n"
                           "- 📍 معرفة الوصول إلى مقعدك أو البوابات\n"
                           "- 📊 معرفة مستوى الازدحام في أي منطقة\n"
                           "- 🎧 طلب مساعدة فورية\n\n"
                           "كيف أقدر أساعدك؟",
            }
        ]

    msgs = st.session_state["messages"]
    if msgs and msgs[-1]["role"] == "user":
        msgs.append({"role": "assistant", "content": ai_respond(msgs[-1]["content"])})

    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Suggested quick questions
    st.markdown("**💡 أسئلة سريعة:**")
    q_cols = st.columns(2)
    current_seat = st.session_state.get("seat_number", "B-14").strip() or "B-14"
    quick_qs = [
        "أين أقرب دورة مياه لذوي الإعاقة؟",
        "ما مستوى الازدحام عند بوابة A؟",
        f"كيف أصل إلى مقعدي {current_seat}؟",
        "هل الغرفة الحسية متاحة الآن؟",
    ]
    for i, q in enumerate(quick_qs):
        with q_cols[i % 2]:
            if st.button(q, key=f"quick_{i}"):
                st.session_state["messages"].append({"role": "user", "content": q})
                st.session_state["messages"].append({"role": "assistant", "content": ai_respond(q)})
                st.rerun()

    # Text input
    user_input = st.chat_input("اكتب سؤالك هنا...")

    if user_input:
        st.session_state["messages"].append({"role": "user", "content": user_input})
        st.session_state["messages"].append({"role": "assistant", "content": ai_respond(user_input)})
        st.rerun()

# ─── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("<br><br>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align:center; color:#94a3b8; font-size:0.78rem; border-top:1px solid #e5e7eb; padding-top:14px;">
  يُسر · مبادرة تقنية لدعم ذوي الإعاقة في ملعب أرامكو · رؤية المملكة 2030 🇸🇦<br>
  <span style="color:#c8e6fa;">Made with IBM Bob</span>
</div>
""", unsafe_allow_html=True) 