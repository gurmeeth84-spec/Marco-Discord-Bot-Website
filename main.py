from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
import hmac
import html
import json
import os
from pathlib import Path
import secrets
import time
import streamlit as st
import pandas as pd

BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "marco_data.json"
NEW_ADMIN_FILE = BASE_DIR / "new admin"

OWNER_PASS_HASH = "868e4d034e3727d3ef64ee2e21f7b7f5a38d0dc424c1b7bb909a37059d6d33d5"
ADMIN_IDLE_TIMEOUT = 1800
LOCKOUT_SECONDS = 0

COUNTRY_ZONES = {
    "India (IST)": "Asia/Kolkata",
    "United States - EST": "America/New_York",
    "United States - PST": "America/Los_Angeles",
    "United Kingdom (GMT)": "Europe/London",
    "Russia - Moscow (MSK)": "Europe/Moscow",
    "Germany (CET)": "Europe/Berlin",
    "UAE - Dubai (GST)": "Asia/Dubai",
    "Singapore (SGT)": "Asia/Singapore",
    "Japan (JST)": "Asia/Tokyo",
    "Australia - Sydney (AEST)": "Australia/Sydney"
}

THEMES = {
    "Black & White": {
        "bg": "radial-gradient(circle at 50% -10%, rgba(255, 255, 255, 0.14) 0%, rgb(12, 12, 12) 45%, rgb(0, 0, 0) 100%)",
        "text": "rgb(255, 255, 255)",
        "muted": "rgb(190, 190, 190)",
        "accent": "rgb(255, 255, 255)",
        "accent_soft": "rgba(255, 255, 255, 0.14)",
        "accent_border": "rgba(255, 255, 255, 0.45)",
        "pill_bg": "rgba(255, 255, 255, 0.16)",
        "pill_text": "rgb(255, 255, 255)",
        "pill_border": "rgba(255, 255, 255, 0.55)",
        "card_bg": "rgb(18, 18, 18)",
        "card_grad": "linear-gradient(145deg, rgba(28, 28, 28, 0.96) 0%, rgba(10, 10, 10, 0.98) 100%)",
        "banner_grad": "linear-gradient(90deg, rgb(18, 18, 18) 0%, rgb(32, 32, 32) 100%)",
        "tab_bg": "rgb(16, 16, 16)",
        "tab_active": "rgb(245, 245, 245)",
        "tab_active_text": "rgb(0, 0, 0)",
        "grayscale": "grayscale(100%)"
    },
    "Marco Violet (Default)": {
        "bg": "radial-gradient(circle at 50% -10%, rgba(124, 92, 255, 0.24) 0%, rgb(13, 13, 18) 45%, rgb(10, 10, 14) 100%)",
        "text": "rgb(240, 241, 247)",
        "muted": "rgb(164, 169, 188)",
        "accent": "rgb(148, 124, 255)",
        "accent_soft": "rgba(124, 92, 255, 0.14)",
        "accent_border": "rgba(148, 124, 255, 0.45)",
        "pill_bg": "rgba(16, 185, 129, 0.2)",
        "pill_text": "rgb(52, 211, 153)",
        "pill_border": "rgba(52, 211, 153, 0.4)",
        "card_bg": "rgb(22, 23, 31)",
        "card_grad": "linear-gradient(145deg, rgba(28, 29, 43, 0.96) 0%, rgba(17, 19, 29, 0.98) 100%)",
        "banner_grad": "linear-gradient(90deg, rgb(20, 22, 31) 0%, rgb(24, 32, 46) 100%)",
        "tab_bg": "rgb(20, 21, 29)",
        "tab_active": "rgb(124, 92, 255)",
        "tab_active_text": "rgb(255, 255, 255)",
        "grayscale": "none"
    },
    "Emerald Matrix": {
        "bg": "radial-gradient(circle at 50% -10%, rgba(16, 185, 129, 0.24) 0%, rgb(9, 18, 15) 45%, rgb(6, 12, 10) 100%)",
        "text": "rgb(236, 253, 245)",
        "muted": "rgb(156, 194, 179)",
        "accent": "rgb(52, 211, 153)",
        "accent_soft": "rgba(16, 185, 129, 0.15)",
        "accent_border": "rgba(52, 211, 153, 0.45)",
        "pill_bg": "rgba(16, 185, 129, 0.22)",
        "pill_text": "rgb(110, 231, 183)",
        "pill_border": "rgba(110, 231, 183, 0.45)",
        "card_bg": "rgb(14, 27, 22)",
        "card_grad": "linear-gradient(145deg, rgba(19, 38, 31, 0.96) 0%, rgba(10, 20, 16, 0.98) 100%)",
        "banner_grad": "linear-gradient(90deg, rgb(13, 28, 23) 0%, rgb(18, 42, 33) 100%)",
        "tab_bg": "rgb(13, 25, 20)",
        "tab_active": "rgb(16, 185, 129)",
        "tab_active_text": "rgb(255, 255, 255)",
        "grayscale": "none"
    },
    "Crimson Tactical": {
        "bg": "radial-gradient(circle at 50% -10%, rgba(239, 68, 68, 0.25) 0%, rgb(20, 11, 13) 45%, rgb(13, 7, 9) 100%)",
        "text": "rgb(254, 242, 242)",
        "muted": "rgb(202, 165, 168)",
        "accent": "rgb(248, 113, 113)",
        "accent_soft": "rgba(239, 68, 68, 0.16)",
        "accent_border": "rgba(248, 113, 113, 0.45)",
        "pill_bg": "rgba(239, 68, 68, 0.22)",
        "pill_text": "rgb(252, 165, 165)",
        "pill_border": "rgba(252, 165, 165, 0.45)",
        "card_bg": "rgb(30, 17, 20)",
        "card_grad": "linear-gradient(145deg, rgba(42, 22, 26, 0.96) 0%, rgba(22, 12, 14, 0.98) 100%)",
        "banner_grad": "linear-gradient(90deg, rgb(30, 16, 19) 0%, rgb(46, 21, 25) 100%)",
        "tab_bg": "rgb(27, 15, 18)",
        "tab_active": "rgb(220, 38, 38)",
        "tab_active_text": "rgb(255, 255, 255)",
        "grayscale": "none"
    },
    "Cyber Ocean": {
        "bg": "radial-gradient(circle at 50% -10%, rgba(14, 165, 233, 0.25) 0%, rgb(10, 16, 26) 45%, rgb(7, 11, 19) 100%)",
        "text": "rgb(240, 249, 255)",
        "muted": "rgb(158, 184, 207)",
        "accent": "rgb(56, 189, 248)",
        "accent_soft": "rgba(14, 165, 233, 0.16)",
        "accent_border": "rgba(56, 189, 248, 0.45)",
        "pill_bg": "rgba(14, 165, 233, 0.22)",
        "pill_text": "rgb(125, 211, 252)",
        "pill_border": "rgba(125, 211, 252, 0.45)",
        "card_bg": "rgb(16, 25, 39)",
        "card_grad": "linear-gradient(145deg, rgba(21, 34, 52, 0.96) 0%, rgba(12, 19, 31, 0.98) 100%)",
        "banner_grad": "linear-gradient(90deg, rgb(15, 24, 38) 0%, rgb(20, 36, 56) 100%)",
        "tab_bg": "rgb(14, 22, 35)",
        "tab_active": "rgb(2, 132, 199)",
        "tab_active_text": "rgb(255, 255, 255)",
        "grayscale": "none"
    }
}

st.set_page_config(
    page_title="MARCO | RP Checker",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

INVITE_URL = "https://discord.com/oauth2/authorize?client_id=1512181751576002560&scope=bot%20applications.commands&permissions=4466750"


def clean(val: str, limit: int = 300) -> str:
    if not isinstance(val, str):
        return ""
    filtered = "".join(ch for ch in val if ch.isprintable())
    return html.escape(" ".join(filtered.strip().split())[:limit])


def allow_action(key: str, gap: float = 1.5) -> bool:
    now = time.time()
    if now - st.session_state.get(key, 0.0) < gap:
        return False
    st.session_state[key] = now
    return True


def load_staff_credentials() -> dict:
    creds = {}
    if not NEW_ADMIN_FILE.exists():
        NEW_ADMIN_FILE.write_text("Marco Hero : @Marco2009\n", encoding="utf-8")
    try:
        for line in NEW_ADMIN_FILE.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or ":" not in stripped:
                continue
            raw_user, raw_pass = stripped.split(":", 1)
            u_clean = " ".join(raw_user.strip().split())
            p_clean = raw_pass.strip()
            if u_clean and p_clean:
                creds[u_clean.lower()] = {"display_name": u_clean, "password": p_clean}
    except Exception:
        pass
    if "marco hero" not in creds:
        creds["marco hero"] = {"display_name": "Marco Hero", "password": "@Marco2009"}
    return creds


def authenticate_staff(username: str, password: str) -> tuple:
    if not isinstance(username, str) or not isinstance(password, str):
        return False, "", False
    u_key = " ".join(username.strip().split()).lower()
    if not u_key or not password:
        return False, "", False

    is_owner_pass = hmac.compare_digest(
        hashlib.sha256(password.encode("utf-8")).hexdigest(),
        OWNER_PASS_HASH
    )

    staff_map = load_staff_credentials()
    entry = staff_map.get(u_key)
    if entry and hmac.compare_digest(password.encode("utf-8"), entry["password"].encode("utf-8")):
        is_owner = (u_key == "marco hero") or is_owner_pass
        return True, entry["display_name"], is_owner

    return False, "", False


def default_telemetry() -> dict:
    return {
        "status": "Online",
        "version": "v2.4 Enterprise",
        "ping": "18 ms",
        "uptime": "99.98%"
    }


def default_store() -> dict:
    return {
        "failed_attempts": [],
        "lockout_until": 0.0,
        "telemetry": default_telemetry(),
        "tickets": [
            {"ID": "HLP-1042", "Type": "⚖️ RP Complaint", "User": "Alex_Vance", "Subject": "RDM near Central Bank", "Details": "Player shot without RP initiation. Clip attached.", "Status": "🟡 Pending Review", "PrivateKey": "TKT-5510A8C1", "AuthorReply": "Investigating clip and checking server logs."},
            {"ID": "HLP-1041", "Type": "🆘 Bot Help", "User": "Officer_Miller", "Subject": "Need help setting up /setup-verify", "Details": "How do I assign the Citizen role after verification?", "Status": "🟡 Pending Review", "PrivateKey": "TKT-8821F4B9", "AuthorReply": ""}
        ],
        "suggestions": [
            {"ID": "SUG-101", "User": "Marcus_Reed", "Category": "⚖️ RP Complaints", "Suggestion": "Add automatic Discord voice channel clip attachment support.", "Status": "🟢 Replied", "PrivateKey": "MARCO-7741D2E9", "AuthorReply": "Added to our v2.5 roadmap! Video & audio clip links are now supported."}
        ]
    }


def load_store() -> dict:
    base = default_store()
    if not DATA_FILE.exists():
        return base
    try:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return base
        for key in ["tickets", "suggestions"]:
            if isinstance(raw.get(key), type(base[key])):
                base[key] = raw[key]
        if isinstance(raw.get("telemetry"), dict):
            for tk, tv in default_telemetry().items():
                val = raw["telemetry"].get(tk)
                if isinstance(val, str) and val.strip():
                    base["telemetry"][tk] = val.strip()[:40]
    except Exception:
        return default_store()
    return base


def save_store() -> None:
    payload = {
        "failed_attempts": [],
        "lockout_until": 0.0,
        "telemetry": st.session_state.telemetry,
        "tickets": st.session_state.tickets[:50],
        "suggestions": st.session_state.suggestions[:40]
    }
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(DATA_FILE)


def init_state() -> None:
    persisted = load_store()
    defaults = {
        "admin_logged_in": False,
        "is_owner_login": False,
        "admin_user": "",
        "admin_last_active": 0.0,
        "show_login_box": False,
        "selected_country": "India (IST)",
        "selected_theme": "Marco Violet (Default)",
        "failed_attempts": [],
        "lockout_until": 0.0,
        "telemetry": persisted["telemetry"],
        "unlocked_keys": {},
        "notice": "",
        "tickets": persisted["tickets"],
        "suggestions": persisted["suggestions"]
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    st.session_state.failed_attempts = []
    st.session_state.lockout_until = 0.0

    if st.session_state.admin_logged_in:
        if time.time() - st.session_state.admin_last_active > ADMIN_IDLE_TIMEOUT:
            st.session_state.admin_logged_in = False
            st.session_state.is_owner_login = False
            st.session_state.admin_user = ""
            st.session_state.notice = "🔒 Session timed out after 30 minutes of inactivity."
        else:
            st.session_state.admin_last_active = time.time()


def apply_theme_css(theme_name: str) -> None:
    t = THEMES.get(theme_name, THEMES["Marco Violet (Default)"])
    st.markdown(f"""
    <style>
        html {{ scroll-behavior: smooth; }}
        .stApp {{
            background: {t['bg']};
            color: {t['text']};
            filter: {t['grayscale']};
        }}
        .stApp .main .block-container {{
            padding-bottom: 112px !important;
        }}
        footer, header {{ visibility: hidden; }}
        @keyframes fadeSlideUp {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .brand-row {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .brand-emblem {{
            width: 46px;
            height: 46px;
            border-radius: 12px;
            background: {t['accent_soft']};
            border: 1px solid {t['accent_border']};
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.45rem;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.3);
        }}
        .brand-title {{
            font-size: 1.95rem;
            font-weight: 900;
            color: {t['text']};
            margin: 0;
            line-height: 1.15;
        }}
        .clock-bar {{
            font-size: 0.86rem;
            font-weight: 700;
            color: {t['accent']};
            background: {t['accent_soft']};
            border: 1px solid {t['accent_border']};
            display: inline-block;
            padding: 6px 12px;
            border-radius: 10px;
        }}
        .hero-headline {{ font-size: 2.85rem; font-weight: 900; color: {t['text']}; line-height: 1.15; margin-bottom: 10px; animation: fadeSlideUp 0.3s ease-out; }}
        .hero-accent {{ color: {t['accent']}; }}
        .hero-green {{
            color: {t['pill_text']};
            font-weight: 900;
        }}
        .hero-pill {{
            background: {t['pill_bg']}; color: {t['pill_text']};
            border: 1px solid {t['pill_border']}; padding: 2px 12px; border-radius: 8px; font-weight: 800;
        }}
        .hero-sub {{ font-size: 1.06rem; color: {t['muted']}; line-height: 1.5; margin-bottom: 14px; }}
        .hero-stats {{ display: flex; flex-wrap: wrap; gap: 20px; margin-top: 14px; font-size: 0.9rem; color: {t['muted']}; }}
        .hero-stats b {{ color: {t['text']}; }}
        .telemetry-card {{
            margin-top: 6px;
            background: {t['card_grad']};
            border: 1px solid {t['accent_border']};
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 10px 26px rgba(0, 0, 0, 0.35);
            animation: fadeSlideUp 0.3s ease-out;
        }}
        .telemetry-head {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
            gap: 8px;
            flex-wrap: wrap;
        }}
        .telemetry-title {{
            font-size: 1.02rem;
            font-weight: 800;
            color: {t['text']};
        }}
        .telemetry-badge {{
            font-size: 0.75rem;
            font-weight: 700;
            color: {t['pill_text']};
            background: {t['pill_bg']};
            border: 1px solid {t['pill_border']};
            padding: 3px 10px;
            border-radius: 999px;
        }}
        .telemetry-grid {{
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
        }}
        .telemetry-box {{
            background: rgba(255, 255, 255, 0.04);
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-radius: 10px;
            padding: 10px 12px;
        }}
        .telemetry-lbl {{
            font-size: 0.75rem;
            color: {t['muted']};
            margin-bottom: 3px;
        }}
        .telemetry-val {{
            font-size: 0.98rem;
            font-weight: 800;
            color: {t['text']};
        }}
        .guard-feed {{
            margin-top: 12px;
            background: {t['card_bg']};
            border: 1px solid rgba(255, 255, 255, 0.09);
            border-radius: 14px;
            padding: 14px 16px;
        }}
        .guard-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 7px 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.06);
            font-size: 0.86rem;
            color: {t['muted']};
        }}
        .guard-row:last-child {{ border-bottom: none; }}
        .guard-row b {{ color: {t['text']}; }}
        .sec-title {{ font-size: 1.5rem; font-weight: 800; color: {t['text']}; margin: 20px 0 12px 0; }}
        .docs-card {{
            background: {t['card_bg']}; border: 1px solid rgba(255, 255, 255, 0.09);
            border-radius: 12px; padding: 18px; margin-bottom: 12px;
            transition: transform 0.2s ease, border-color 0.2s ease; animation: fadeSlideUp 0.3s ease-out;
        }}
        .docs-card:hover {{ border-color: {t['accent_border']}; transform: translateY(-2px); }}
        .docs-title {{ color: {t['text']}; font-size: 1.06rem; font-weight: 700; margin-bottom: 6px; }}
        .docs-desc {{ color: {t['muted']}; font-size: 0.92rem; line-height: 1.48; margin: 0; }}
        .docs-tag {{ display: inline-block; margin-top: 10px; font-size: 0.78rem; font-weight: 600; color: {t['pill_text']}; }}
        .discord-embed {{
            background: rgb(43, 45, 49);
            border-left: 4px solid {t['accent']};
            border-radius: 8px;
            padding: 12px 14px;
            margin-top: 8px;
            font-size: 0.85rem;
            color: rgb(219, 222, 225);
            line-height: 1.45;
        }}
        .discord-embed-title {{
            font-weight: 800;
            color: rgb(255, 255, 255);
            margin-bottom: 4px;
        }}
        .banner-box {{
            background: {t['banner_grad']};
            border: 1px solid rgba(255, 255, 255, 0.09); border-radius: 14px; padding: 20px 24px;
            margin-top: 16px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
        }}
        .banner-num {{ font-size: 2rem; font-weight: 900; color: {t['text']}; }}
        .live-pill {{
            background: {t['accent_soft']}; border: 1px solid {t['accent_border']};
            color: {t['accent']}; padding: 6px 14px; border-radius: 20px; font-size: 0.82rem; font-weight: 700;
        }}
        .stButton > button, .stFormSubmitButton > button {{
            border-radius: 9px !important;
            font-weight: 700 !important;
            border: 1px solid {t['accent_border']} !important;
            background: {t['card_bg']} !important;
            color: {t['text']} !important;
            transition: transform 0.15s ease;
        }}
        .stButton > button:hover, .stFormSubmitButton > button:hover {{
            transform: translateY(-1px);
            border-color: {t['accent']} !important;
        }}
        .stLinkButton > a {{
            border-radius: 10px !important;
            font-weight: 800 !important;
            font-size: 1rem !important;
            background: rgb(88, 101, 242) !important;
            border: 1px solid rgb(121, 131, 245) !important;
            color: rgb(255, 255, 255) !important;
            box-shadow: 0 6px 20px rgba(88, 101, 242, 0.42) !important;
            transition: transform 0.15s ease, background 0.15s ease, box-shadow 0.15s ease;
        }}
        .stLinkButton > a:hover {{
            transform: translateY(-1px);
            background: rgb(71, 82, 196) !important;
            border-color: rgb(148, 156, 247) !important;
            color: rgb(255, 255, 255) !important;
            box-shadow: 0 8px 24px rgba(88, 101, 242, 0.58) !important;
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 10px; justify-content: center; background-color: {t['tab_bg']};
            padding: 8px; border-radius: 12px; border: 1px solid rgba(255, 255, 255, 0.08);
            flex-wrap: wrap;
        }}
        .stTabs [data-baseweb="tab"] {{
            height: 40px; border-radius: 8px; background: {t['accent_soft']};
            color: {t['text']}; font-weight: 600; padding: 0 18px;
            border-bottom: 2px solid transparent;
        }}
        .stTabs [aria-selected="true"] {{
            background: {t['accent_soft']} !important;
            color: {t['text']} !important;
            border-bottom: 2px solid {t['accent']} !important;
        }}
        @media (max-width: 768px) {{
            .brand-title {{ font-size: 1.45rem; }}
            .hero-headline {{ font-size: 1.95rem; }}
            .telemetry-grid {{ grid-template-columns: 1fr; }}
        }}
    </style>
    """, unsafe_allow_html=True)


def get_country_clock(country_label: str) -> str:
    tz_name = COUNTRY_ZONES.get(country_label, "Asia/Kolkata")
    now_tz = datetime.now(ZoneInfo(tz_name))
    return now_tz.strftime("%I:%M:%S %p • %b %d, %Y")


def render_board(items: list, body_col: str, kind: str) -> None:
    f1, f2 = st.columns([2, 1])
    search_q = clean(f1.text_input(f"Search {kind} by ID, User, or Keyword", key=f"q_{kind}", max_chars=60), 60).lower()
    status_f = f2.selectbox("Status Filter", ["All", "Pending", "Replied"], key=f"st_{kind}")

    filtered = []
    for item in items:
        if status_f == "Pending" and "Replied" in item["Status"]:
            continue
        if status_f == "Replied" and "Replied" not in item["Status"]:
            continue
        haystack = f"{item['ID']} {item['User']} {item.get('Subject', '')} {item[body_col]}".lower()
        if search_q and search_q not in haystack:
            continue
        filtered.append(item)

    rows = []
    for item in filtered:
        can_read = st.session_state.admin_logged_in or hmac.compare_digest(
            str(st.session_state.unlocked_keys.get(item["ID"], "")),
            str(item["PrivateKey"])
        )
        reply_txt = (item["AuthorReply"] or "No reply yet") if can_read else ("🔒 Private (Author Only)" if item["AuthorReply"] else "Pending")
        row = {"ID": item["ID"], "User": item["User"]}
        if "Type" in item:
            row["Type"] = item["Type"]
        if "Category" in item:
            row["Category"] = item["Category"]
        if "Subject" in item:
            row["Subject"] = item["Subject"]
        row[body_col] = item[body_col]
        row["Status"] = item["Status"]
        row["Admin Reply"] = reply_txt
        rows.append(row)

    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.info(f"No {kind.lower()} records match your current filter.")

    if st.session_state.admin_logged_in and items:
        st.markdown("---")
        role_tag = "Owner" if st.session_state.is_owner_login else "Admin"
        st.markdown(f"#### 👑 {role_tag} Panel ({st.session_state.admin_user})")
        labels = [f"{x['ID']} — {x['User']}: {x[body_col][:40]}" for x in items]
        idx = labels.index(st.selectbox(f"Select {kind}", labels, key=f"sel_{kind}"))

        with st.form(f"reply_form_{kind}", clear_on_submit=True):
            reply_val = st.text_input("Private Response to Author", max_chars=400)
            sent = st.form_submit_button("📨 Send Answer to Author", use_container_width=True)
        if sent:
            r_clean = clean(reply_val, 400)
            if r_clean:
                items[idx]["AuthorReply"] = f"[{st.session_state.admin_user}]: {r_clean}"
                items[idx]["Status"] = "🟢 Replied"
                save_store()
                st.session_state.notice = f"✅ Private answer sent for {items[idx]['ID']}."
                st.rerun()
            else:
                st.error("Write a reply before sending.")

        if kind == "Ticket":
            c1, c2, c3 = st.columns(3)
            if c1.button("✅ Approve & Remove", key="app_tkt", use_container_width=True):
                items.pop(idx)
                save_store()
                st.rerun()
            if c2.button("🚫 Cancel Ticket", key="can_tkt", use_container_width=True):
                items.pop(idx)
                save_store()
                st.rerun()
            if c3.button("🗑️ Delete Ticket", key="del_tkt", use_container_width=True):
                items.pop(idx)
                save_store()
                st.rerun()
        elif st.button("🗑️ Delete Suggestion", key="del_sug", use_container_width=True):
            items.pop(idx)
            save_store()
            st.rerun()
    elif not st.session_state.admin_logged_in:
        st.caption("🔒 Log in via **ADMINISTRATORS LOGIN** at top right to reply or manage items.")


init_state()
apply_theme_css(st.session_state.selected_theme)

top_l, top_r = st.columns([6.8, 2.2])
with top_l:
    st.markdown("""
    <div class="brand-row">
        <div class="brand-emblem">🛡️</div>
        <div class="brand-title"><span class="hero-pill">MARCO | RP Checker</span></div>
    </div>
    """, unsafe_allow_html=True)

with top_r:
    if st.session_state.admin_logged_in:
        role_label = "👑 Owner" if st.session_state.is_owner_login else "🪪 Admin"
        st.success(f"{role_label}: **{st.session_state.admin_user}**")
        if st.button("🎩 Logout", key="logout_btn", use_container_width=True):
            st.session_state.admin_logged_in = False
            st.session_state.is_owner_login = False
            st.session_state.admin_user = ""
            st.session_state.admin_last_active = 0.0
            st.session_state.show_login_box = False
            st.rerun()
    elif st.button("🔐 ADMINISTRATORS LOGIN", key="login_btn", use_container_width=True):
        st.session_state.show_login_box = not st.session_state.show_login_box

if st.session_state.show_login_box and not st.session_state.admin_logged_in:
    _, box_col = st.columns([4.3, 2.7])
    with box_col:
        now = time.time()
        if LOCKOUT_SECONDS > 0 and now < st.session_state.lockout_until:
            rem = int(st.session_state.lockout_until - now)
            st.error(f"🍿 **Timeout Active!** Try again in **{rem // 3600}h {(rem % 3600) // 60}m {rem % 60}s**.")
        else:
            with st.form("admin_login"):
                st.markdown("#### 🛡️ Administrator & Owner Access")
                u_in = st.text_input("Username", placeholder="Enter your admin or owner name", max_chars=40)
                p_in = st.text_input("Password", type="password", placeholder="Enter your password", max_chars=40)
                if st.form_submit_button("👀 Login", use_container_width=True) and allow_action("login_ts"):
                    ok, disp_name, is_owner = authenticate_staff(u_in, p_in)
                    if ok:
                        st.session_state.admin_logged_in = True
                        st.session_state.is_owner_login = is_owner
                        st.session_state.admin_user = disp_name
                        st.session_state.admin_last_active = now
                        st.session_state.show_login_box = False
                        st.session_state.failed_attempts = []
                        st.session_state.lockout_until = 0.0
                        save_store()
                        st.rerun()
                    else:
                        st.error("💀 Invalid username or password.")

if st.session_state.admin_logged_in and st.session_state.is_owner_login:
    with st.expander("👑 Owner Controls — Edit Bot Health & Telemetry Card"):
        with st.form("owner_telemetry_form"):
            oc1, oc2, oc3, oc4 = st.columns(4)
            t_status = oc1.text_input("Bot Status", value=st.session_state.telemetry["status"], max_chars=24)
            t_ver = oc2.text_input("Version", value=st.session_state.telemetry["version"], max_chars=24)
            t_ping = oc3.text_input("Latency / Ping", value=st.session_state.telemetry["ping"], max_chars=20)
            t_up = oc4.text_input("Uptime", value=st.session_state.telemetry["uptime"], max_chars=20)
            if st.form_submit_button("💾 Save Telemetry Card", use_container_width=True):
                st.session_state.telemetry = {
                    "status": clean(t_status, 24) or "Online",
                    "version": clean(t_ver, 24) or "v2.4 Enterprise",
                    "ping": clean(t_ping, 20) or "18 ms",
                    "uptime": clean(t_up, 20) or "99.98%"
                }
                save_store()
                st.success("✅ Bot Health & Telemetry Card updated!")
                st.rerun()

st.divider()

h_l, h_r = st.columns([1.15, 1.15])
with h_l:
    st.markdown('<div class="hero-headline">Everything your <span class="hero-green">RP Server</span><br>needs, <span class="hero-accent">in one bot.</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Stop nukes and raids before they wreck your server. Built-in RP complaint portals, verification gates, modal polls, and instant role recovery.</div>', unsafe_allow_html=True)
    st.link_button("🐽 Add to Discord", INVITE_URL, use_container_width=True)
    st.markdown('<div class="hero-stats"><span><b>1,480+</b> protected servers</span><span><b>640,000+</b> verified members</span><span>★ 4.9/5 rating</span></div>', unsafe_allow_html=True)
with h_r:
    st.markdown(f"""
    <div class="telemetry-card">
        <div class="telemetry-head">
            <div class="telemetry-title">📡 Bot Health &amp; Telemetry Card</div>
            <div class="telemetry-badge">● {html.escape(st.session_state.telemetry['status'])}</div>
        </div>
        <div class="telemetry-grid">
            <div class="telemetry-box">
                <div class="telemetry-lbl">Release Build</div>
                <div class="telemetry-val">{html.escape(st.session_state.telemetry['version'])}</div>
            </div>
            <div class="telemetry-box">
                <div class="telemetry-lbl">Gateway Ping</div>
                <div class="telemetry-val">{html.escape(st.session_state.telemetry['ping'])}</div>
            </div>
            <div class="telemetry-box">
                <div class="telemetry-lbl">Uptime SLA</div>
                <div class="telemetry-val">{html.escape(st.session_state.telemetry['uptime'])}</div>
            </div>
            <div class="telemetry-box">
                <div class="telemetry-lbl">Active Tickets / Ideas</div>
                <div class="telemetry-val">{len(st.session_state.tickets)} Tickets • {len(st.session_state.suggestions)} Ideas</div>
            </div>
        </div>
    </div>
    <div class="guard-feed">
        <div class="guard-row"><span>🛡️ <b>Anti-Nuke Engine</b></span><span>Armed • 2-Action Limit</span></div>
        <div class="guard-row"><span>⚖️ <b>RP Complaint Desk</b></span><span>Private Channels Ready</span></div>
        <div class="guard-row"><span>✅ <b>Role Verification</b></span><span>Instant Auto-Assign</span></div>
    </div>
    """, unsafe_allow_html=True)

st.write("")
tab_home, tab_cmds, tab_sug, tab_help = st.tabs(["🏠 Home", "⌨️ Slash Commands", "💡 Suggestions", "🆘 Help & Complaints"])

with tab_home:
    st.markdown('<div class="sec-title">Start here</div>', unsafe_allow_html=True)
    s1, s2, s3 = st.columns(3)
    s1.markdown("<div class='docs-card'><div class='docs-title'>⚡ Quick start</div><p class='docs-desc'>Invite MARCO | RP Checker and enable server protection in minutes.</p><span class='docs-tag'>Owner Ready →</span></div>", unsafe_allow_html=True)
    s2.markdown("<div class='docs-card'><div class='docs-title'>🎛️ All-in-one RP suite</div><p class='docs-desc'>Verification panels, complaint tickets, and polls in one bot.</p><span class='docs-tag'>Clean Setup →</span></div>", unsafe_allow_html=True)
    s3.markdown("<div class='docs-card'><div class='docs-title'>🔄 Auto Recovery</div><p class='docs-desc'>Strips roles, recovers deleted channels/roles, and reverts role edits.</p><span class='docs-tag'>24/7 Guard →</span></div>", unsafe_allow_html=True)

    st.markdown('<div class="sec-title">Features</div>', unsafe_allow_html=True)
    g1, g2, g3 = st.columns(3)
    g1.markdown("<div class='docs-card'><div class='docs-title'>🛡️ Anti-Nuke & Whitelist</div><p class='docs-desc'>Enforce limits via <b>/save-server</b> with owner-controlled <b>/whitelist</b>.</p><span class='docs-tag'>● Server Owner</span></div>", unsafe_allow_html=True)
    g1.markdown("<div class='docs-card'><div class='docs-title'>📊 Modal Poll System</div><p class='docs-desc'>Create 2–10 option polls with <b>/poll</b>, live bars, and Close Poll.</p><span class='docs-tag'>● Live Votes</span></div>", unsafe_allow_html=True)
    g2.markdown("<div class='docs-card'><div class='docs-title'>✅ Member Verification</div><p class='docs-desc'>Verify new members with <b>/setup-verify</b> and custom welcome titles.</p><span class='docs-tag'>● Auto Role</span></div>", unsafe_allow_html=True)
    g2.markdown("<div class='docs-card'><div class='docs-title'>🚨 Anti-Raid Guard</div><p class='docs-desc'>Strips roles from non-whitelisted users or bots on mass deletion.</p><span class='docs-tag'>● Instant Action</span></div>", unsafe_allow_html=True)
    g3.markdown("<div class='docs-card'><div class='docs-title'>⚖️ RP Complaint Portal</div><p class='docs-desc'>Open private ticket channels with decision buttons via <b>/setup-complaint</b>.</p><span class='docs-tag'>● Staff Portal</span></div>", unsafe_allow_html=True)
    g3.markdown("<div class='docs-card'><div class='docs-title'>♻️ Channel & Role Recovery</div><p class='docs-desc'>Recovers deleted channels/roles and reverts unauthorized role changes.</p><span class='docs-tag'>● Rollback</span></div>", unsafe_allow_html=True)

    st.markdown('<div class="sec-title">Frequently Asked Questions</div>', unsafe_allow_html=True)
    with st.expander("How does Anti-Nuke protect my server automatically?"):
        st.write("Once the Server Owner runs /save-server, any non-whitelisted user or bot deleting more than 2 channels/roles in 5 minutes or editing more than 2 roles in 1 minute has their roles stripped immediately while deleted channels and roles are restored.")
    with st.expander("Who can read admin replies on Suggestions and Tickets?"):
        st.write("Only the original submitter (using the unique 8-character private key generated upon submission) or a logged-in Administrator can view private responses.")
    with st.expander("How do I whitelist trusted co-owners or staff bots?"):
        st.write("The Server Owner can run /whitelist-add to authorize trusted members or bots and /whitelist-remove at any time to revoke access.")

    st.markdown('<div class="banner-box"><div><div class="banner-num">89,320+</div><div class="docs-desc">RP complaints resolved &amp; 3,190 nuke attempts blocked</div></div><div class="live-pill">● 1,480 servers protected</div></div>', unsafe_allow_html=True)

with tab_cmds:
    st.subheader("⌨️ Marco RP Checker - Admin Command Guide")
    st.info("🔐 **Permissions Notice:** Admin commands require **Administrator**. Security commands require **Server Owner**. Filter or click any command for full usage.")

    cf1, cf2 = st.columns([2, 1])
    cmd_q = clean(cf1.text_input("Search Command or Feature", placeholder="e.g. whitelist, poll, verify, save-server", max_chars=40), 40).lower()
    perm_q = cf2.selectbox("Filter by Permission", ["All", "Administrator", "Server Owner", "Everyone / Staff"])

    cmds = [
        ("1. /setup-verify", "/setup-verify role:@Role welcome: Title", "Administrator", "Post verification panel.", "Posts a verification panel that assigns the chosen role and displays your welcome title after verification."),
        ("2. /setup-complaint", "/setup-complaint", "Administrator", "Post complaint portal with private channels & decision buttons.", "Creates a complaint portal that opens private ticket channels with quick staff decision buttons."),
        ("3. /poll", "/poll", "Administrator", "Modal poll creator (2-10 options), live progress bars & Close Poll.", "Opens a modal poll creator supporting 2 to 10 options, real-time progress bars, and Close Poll."),
        ("4. Anti-Nuke (Server Owner)", "/save-server • /whitelist • /whitelist-add • /whitelist-remove", "Server Owner", "Auto strips roles & recovers deleted channels/roles & reverts role changes.", "Strips roles from non-whitelisted offenders, recovers deleted channels/roles, reverts role changes, and manages whitelist access."),
        ("5. /help", "/help", "Everyone / Staff", "Show this guide.", "Displays the command guide and permission requirements directly in Discord.")
    ]
    for title, syntax, perm, summary, desc in cmds:
        if perm_q != "All" and perm != perm_q:
            continue
        if cmd_q and cmd_q not in f"{title} {syntax} {summary} {desc}".lower():
            continue
        with st.expander(f"{title} — {summary}"):
            st.markdown(f"**Syntax:** `{syntax}` | **Permission:** `{perm}`")
            st.write(desc)

    st.markdown('<div class="sec-title">Quick-Setup Copy Snippets</div>', unsafe_allow_html=True)
    sn1, sn2, sn3 = st.columns(3)
    with sn1:
        st.caption("1. Enable Server Shield (Owner)")
        st.code("/save-server", language="text")
    with sn2:
        st.caption("2. Launch Verification Gate (Admin)")
        st.code("/setup-verify role:@Citizen welcome:Welcome to RP", language="text")
    with sn3:
        st.caption("3. Open Complaint Portal (Admin)")
        st.code("/setup-complaint", language="text")

    st.markdown('<div class="sec-title">Live Discord Embed Previews</div>', unsafe_allow_html=True)
    c_img1, c_img2, c_img3 = st.columns(3)
    with c_img1:
        st.markdown("""
        <div class='docs-card'>
            <div class='docs-title'>🛡️ Anti-Nuke & Complaint Embed</div>
            <div class='discord-embed'>
                <div class='discord-embed-title'>🛡️ MARCO Anti-Nuke Active</div>
                Server snapshot saved. Mass channel/role edits automatically strip offender roles and restore state.
            </div>
        </div>
        """, unsafe_allow_html=True)
    with c_img2:
        st.markdown("""
        <div class='docs-card'>
            <div class='docs-title'>📋 Whitelist Manager Embed</div>
            <div class='discord-embed'>
                <div class='discord-embed-title'>✅ Trusted Staff Whitelist</div>
                • Owner: @Marco2009<br>
                • Co-Lead: @AdminStaff<br>
                Use /whitelist-add or /whitelist-remove.
            </div>
        </div>
        """, unsafe_allow_html=True)
    with c_img3:
        st.markdown("""
        <div class='docs-card'>
            <div class='docs-title'>📘 In-Discord /help Embed</div>
            <div class='discord-embed'>
                <div class='discord-embed-title'>⌨️ MARCO Command Directory</div>
                • /setup-verify — Gate Panel<br>
                • /setup-complaint — Ticket Desk<br>
                • /poll — Live Modal Voting
            </div>
        </div>
        """, unsafe_allow_html=True)

with tab_sug:
    st.subheader("💡 Bot Feature Suggestions")
    st.write("Only the suggestion author (with their private key) or a logged-in admin can view admin replies.")
    sc1, sc2 = st.columns([1, 1.35])
    with sc1:
        with st.form("sug_form", clear_on_submit=True):
            u_s = st.text_input("Your Name / Discord *", max_chars=60)
            c_s = st.selectbox("Category *", ["⚖️ RP Complaints", "📊 Poll System", "🛡️ Anti-Nuke & Whitelist", "✅ Verification", "🚀 New Bot Feature"])
            t_s = st.text_area("Your Suggestion *", max_chars=800)
            if st.form_submit_button("💡 Submit Suggestion", use_container_width=True) and allow_action("sug_ts"):
                cu, ct = clean(u_s, 60), clean(t_s, 800)
                if cu and ct:
                    sid = f"SUG-{secrets.randbelow(900) + 102}"
                    skey = f"MARCO-{secrets.token_hex(4).upper()}"
                    st.session_state.suggestions.insert(0, {"ID": sid, "User": cu, "Category": c_s, "Suggestion": ct, "Status": "🟡 Waiting for Admin", "PrivateKey": skey, "AuthorReply": ""})
                    st.session_state.suggestions = st.session_state.suggestions[:40]
                    st.session_state.unlocked_keys[sid] = skey
                    save_store()
                    st.success(f"Saved **{sid}**! Save your private key: **`{skey}`**")
                else:
                    st.error("Enter your name and suggestion.")
        st.markdown("---")
        lid = st.text_input("Suggestion ID", key="s_lid", max_chars=20)
        lkey = st.text_input("Private Key", key="s_lkey", type="password", max_chars=24)
        if st.button("🔓 View Private Admin Reply", key="s_ulock", use_container_width=True) and allow_action("s_unlock_ts", 1.0):
            m = next((x for x in st.session_state.suggestions if x["ID"].upper() == lid.strip().upper() and hmac.compare_digest(x["PrivateKey"], lkey.strip())), None)
            if m:
                st.session_state.unlocked_keys[m["ID"]] = m["PrivateKey"]
                st.success(m["AuthorReply"]) if m["AuthorReply"] else st.info("No reply yet.")
            else:
                st.error("Invalid ID or Private Key.")
    with sc2:
        st.markdown("#### 📋 Community Suggestion Board")
        if st.session_state.notice:
            st.success(st.session_state.notice)
            st.session_state.notice = ""
        render_board(st.session_state.suggestions, "Suggestion", "Suggestion")

with tab_help:
    st.subheader("🆘 Help & RP Complaint Support Center")
    st.write("Submit help or RP complaints below. Admins can send private replies or approve, cancel, or remove tickets.")
    with st.expander("📋 RP Complaint Evidence & Rules Checklist (Read Before Submitting)"):
        st.markdown("""
        * **Valid Video / Clip Proof:** Include an unedited clip link showing the full RP situation and rule break.
        * **Accused Player Details:** Provide exact in-game character name, ID, and approximate server time.
        * **No False Reports:** Submitting fabricated or cropped evidence results in server penalties.
        """)
    hc1, hc2 = st.columns([1, 1.35])
    with hc1:
        with st.form("tkt_form", clear_on_submit=True):
            tp = st.selectbox("Type *", ["⚖️ RP Complaint", "🆘 Bot Help", "🛡️ Anti-Nuke Support", "❓ General Question"])
            u_t = st.text_input("Your Discord Name *", max_chars=60)
            sub_t = st.text_input("Subject / Accused Player *", max_chars=100)
            det_t = st.text_area("Details & Evidence *", max_chars=800)
            if st.form_submit_button("📨 Submit Ticket", use_container_width=True) and allow_action("tkt_ts"):
                cu, cs, cd = clean(u_t, 60), clean(sub_t, 100), clean(det_t, 800)
                if cu and cs and cd:
                    tid = f"HLP-{secrets.randbelow(8900) + 1043}"
                    tkey = f"TKT-{secrets.token_hex(4).upper()}"
                    st.session_state.tickets.insert(0, {"ID": tid, "Type": tp, "User": cu, "Subject": cs, "Details": cd, "Status": "🟡 Pending Review", "PrivateKey": tkey, "AuthorReply": ""})
                    st.session_state.tickets = st.session_state.tickets[:50]
                    st.session_state.unlocked_keys[tid] = tkey
                    save_store()
                    st.success(f"Ticket **{tid}** created! Save your private key: **`{tkey}`**")
                else:
                    st.error("Fill in all required fields.")
        st.markdown("---")
        tlid = st.text_input("Ticket ID", key="t_lid", max_chars=20)
        tlkey = st.text_input("Ticket Private Key", key="t_lkey", type="password", max_chars=24)
        if st.button("🔓 View Private Ticket Reply", key="t_ulock", use_container_width=True) and allow_action("t_unlock_ts", 1.0):
            m = next((x for x in st.session_state.tickets if x["ID"].upper() == tlid.strip().upper() and hmac.compare_digest(x["PrivateKey"], tlkey.strip())), None)
            if m:
                st.session_state.unlocked_keys[m["ID"]] = m["PrivateKey"]
                st.success(m["AuthorReply"]) if m["AuthorReply"] else st.info("No reply yet.")
            else:
                st.error("Invalid Ticket ID or Private Key.")
    with hc2:
        st.markdown("#### 📂 Active Help & Complaint Tickets")
        render_board(st.session_state.tickets, "Details", "Ticket")

st.divider()
ft_copy, ft_country, ft_theme, ft_clock = st.columns([2.6, 1.8, 1.8, 2.2])
with ft_copy:
    st.markdown("<div style='color:rgb(156, 162, 180); font-size:0.9rem; padding-top:6px;'>© 2026 <b>MARCO | RP Checker</b> — Built By Gurmeet Singh Talwar</div>", unsafe_allow_html=True)
with ft_country:
    chosen_country = st.selectbox(
        "Select Country",
        list(COUNTRY_ZONES.keys()),
        index=list(COUNTRY_ZONES.keys()).index(st.session_state.selected_country) if st.session_state.selected_country in COUNTRY_ZONES else 0,
        key="country_selector",
        label_visibility="collapsed"
    )
    if chosen_country != st.session_state.selected_country:
        st.session_state.selected_country = chosen_country
        st.rerun()
with ft_theme:
    theme_keys = list(THEMES.keys())
    chosen_theme = st.selectbox(
        "Website Theme",
        theme_keys,
        index=theme_keys.index(st.session_state.selected_theme) if st.session_state.selected_theme in theme_keys else 1,
        key="theme_selector",
        label_visibility="collapsed"
    )
    if chosen_theme != st.session_state.selected_theme:
        st.session_state.selected_theme = chosen_theme
        st.rerun()
with ft_clock:
    st.markdown(f"<div class='clock-bar'>🕒 {html.escape(st.session_state.selected_country)}: {html.escape(get_country_clock(st.session_state.selected_country))}</div>", unsafe_allow_html=True)