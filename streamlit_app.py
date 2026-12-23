# streamlit_app_prize_full_final_updated_v2.py
# ------------------------------------------------------------
# FINAL UPDATED FULL CODE
# ✅ Home / Analysis / Report Form
# ✅ No bottom report-form button
# ✅ Report Form only through sidebar
# ✅ Inputs: Name, Roll Number, Age, Email, DOB, Phone, Emergency Contact
# ✅ Removed Department
# ✅ Removed "Required Details"
# ✅ PDF includes top image + entered details + analysis + graphs
# ✅ Removed first 10 samples table from PDF
# ✅ Added Men Stable Level and Women Stable Level in PDF
# ------------------------------------------------------------

import os
import io
import json
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader

import json

from pathlib import Path
import json

BASE_DIR = Path(_file_).resolve().parent

def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

CONFIG_PATH = BASE_DIR / "artifacts" / "config.json"

cfg = load_config(CONFIG_PATH)


# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="BCI EEG Mental Stability Dashboard",
    page_icon="🧠",
    layout="wide",
)


# =========================
# OPTIONAL: LOTTIE
# =========================
def render_lottie(animation: dict, height: int = 220, key: str | None = None):
    try:
        import streamlit.components.v1 as components
        import base64 as _b64
        import json as _json

        payload = _json.dumps(animation).encode("utf-8")
        b64 = _b64.b64encode(payload).decode("ascii")
        html = f"""
        <div style='width:100%;display:flex;justify-content:center;align-items:center;'>
          <script src="https://unpkg.com/@lottiefiles/lottie-player@latest/dist/lottie-player.js"></script>
          <lottie-player
            src="data:application/json;base64,{b64}"
            background="transparent"
            speed="1"
            style="width:100%;height:{height}px;"
            loop
            autoplay>
          </lottie-player>
        </div>
        """
        components.html(html, height=height + 18, key=key)
    except Exception:
        st.write("")


LOTTIE_ORBIT = {
    "v": "5.7.4",
    "fr": 30,
    "ip": 0,
    "op": 120,
    "w": 240,
    "h": 240,
    "nm": "orbit",
    "ddd": 0,
    "assets": [],
    "layers": [
        {
            "ddd": 0,
            "ind": 1,
            "ty": 4,
            "nm": "dot",
            "sr": 1,
            "ks": {
                "o": {"a": 0, "k": 100},
                "r": {"a": 1, "k": [{"t": 0, "s": [0]}, {"t": 120, "s": [360]}]},
                "p": {"a": 0, "k": [120, 120, 0]},
                "a": {"a": 0, "k": [0, 0, 0]},
                "s": {"a": 0, "k": [100, 100, 100]},
            },
            "shapes": [
                {"ty": "el", "p": {"a": 0, "k": [70, 0]}, "s": {"a": 0, "k": [22, 22]}, "nm": "ellipse"},
                {"ty": "fl", "c": {"a": 0, "k": [1, 0.35, 0.85, 1]}, "o": {"a": 0, "k": 100}, "nm": "fill"},
            ],
            "ao": 0,
        }
    ],
}


# =========================
# CSS
# =========================
st.markdown(
    r"""
<style>
.block-container {
    max-width: 100% !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
    padding-top: 0.6rem !important;
    padding-bottom: 1.2rem !important;
}

section.main > div {
    padding-top: 3rem !important;
}

div[data-testid="stHorizontalBlock"] > div:empty,
div[data-testid="stVerticalBlock"] > div:empty {
    display: none !important;
}

div[data-testid="stVerticalBlock"] {
    gap: 0.95rem !important;
}

div[data-testid="column"] {
    display: flex !important;
    flex-direction: column !important;
    justify-content: flex-start !important;
    gap: 0.95rem !important;
    padding-left: 2px !important;
    padding-right: 2px !important;
}

.bci-bg {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background:
        radial-gradient(1200px 600px at 20% 12%, rgba(76,201,240,0.26), transparent 60%),
        radial-gradient(1100px 620px at 90% 20%, rgba(247,37,133,0.22), transparent 55%),
        radial-gradient(900px 520px at 50% 92%, rgba(114,9,183,0.20), transparent 55%),
        linear-gradient(180deg, #060814 0%, #0b1220 35%, #060814 100%);
}

.orb {
    position: fixed;
    width: 520px;
    height: 520px;
    border-radius: 50%;
    filter: blur(38px);
    opacity: 0.22;
    z-index: 0;
    animation: floaty 10s ease-in-out infinite;
}

.orb.one {
    left: -140px;
    top: -120px;
    background: radial-gradient(circle at 30% 30%, #4cc9f0, transparent 60%);
}

.orb.two {
    right: -160px;
    top: 20px;
    background: radial-gradient(circle at 30% 30%, #f72585, transparent 60%);
    animation-delay: 1.2s;
}

.orb.three {
    left: 34%;
    bottom: -180px;
    background: radial-gradient(circle at 30% 30%, #7209b7, transparent 60%);
    animation-delay: 2.1s;
}

@keyframes floaty {
    0% { transform: translate(0px,0px) scale(1); }
    50% { transform: translate(22px, 26px) scale(1.04); }
    100% { transform: translate(0px,0px) scale(1); }
}

section[data-testid="stSidebar"] > div {
    background: rgba(255,255,255,0.93) !important;
    border-right: 1px solid rgba(0,0,0,0.08) !important;
}
section[data-testid="stSidebar"] * {
    color: rgba(0,0,0,0.88) !important;
}

.sidebar-title {
    font-size: 18px;
    font-weight: 950;
    color: #000 !important;
    margin: 0 0 6px 0;
}
.sidebar-sub {
    font-size: 12px;
    color: rgba(0,0,0,0.72) !important;
    line-height: 1.35;
}

.layer {
    position: relative;
    z-index: 1;
}

.fullbox-title {
    width: 100% !important;
    display: block !important;
    box-sizing: border-box !important;
    border-radius: 22px;
    padding: 22px 18px 16px 18px !important;
    border: 1px solid rgba(255,255,255,0.14);
    background: linear-gradient(135deg, rgba(76,201,240,0.18), rgba(247,37,133,0.14), rgba(114,9,183,0.14));
    box-shadow: 0 18px 48px rgba(0,0,0,0.40);
    margin-bottom: 0.9rem;
    overflow: visible !important;
}
.title-big {
    font-size: 30px;
    font-weight: 950;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    color: rgba(255,255,255,0.98);
    margin: 0;
    line-height: 1.25 !important;
    padding-top: 6px !important;
    display: block !important;
    overflow: visible !important;
}

.title-sub {
    margin-top: 8px;
    font-size: 15px;
    color: rgba(255,255,255,0.86);
    line-height: 1.45;
}

.glow-h {
    font-size: 24px;
    font-weight: 950;
    color: #fff;
    text-shadow: 0 0 10px rgba(255,255,255,0.45), 0 0 24px rgba(76,201,240,0.22);
    margin: 0 0 10px 0;
}

.glow-line {
    color: rgba(255,255,255,0.96);
    font-size: 15px;
    line-height: 1.65;
    text-shadow: 0 0 10px rgba(255,255,255,0.22);
}

.uploadcsv-glow {
    font-weight: 950;
    font-size: 16px;
    color: #ffffff;
    text-shadow:
        0 0 10px rgba(255,255,255,0.55),
        0 0 22px rgba(76,201,240,0.28),
        0 0 34px rgba(247,37,133,0.18);
    margin: 10px 0 6px 0;
}

.card {
    border-radius: 20px;
    padding: 16px 16px;
    border: 1px solid rgba(255,255,255,0.14);
    background: rgba(255,255,255,0.07);
    box-shadow: 0 14px 30px rgba(0,0,0,0.28);
}

.glass {
    background: linear-gradient(135deg, rgba(255,255,255,0.11), rgba(255,255,255,0.05));
}

.mini-box {
    border-radius: 16px;
    padding: 12px 12px;
    border: 1px solid rgba(255,255,255,0.16);
    background: rgba(255,255,255,0.06);
    margin-bottom: 10px;
}
.mini-title {
    font-weight: 950;
    font-size: 15px;
    color: rgba(255,255,255,0.98);
    text-shadow: 0 0 10px rgba(255,255,255,0.24);
}
.mini-desc {
    margin-top: 4px;
    font-size: 13.5px;
    color: rgba(255,255,255,0.92);
    text-shadow: 0 0 10px rgba(255,255,255,0.14);
    line-height: 1.5;
}

.kpi {
    border-radius: 18px;
    padding: 14px;
    border: 1px solid rgba(255,255,255,0.14);
    background: linear-gradient(135deg, rgba(255,255,255,0.12), rgba(255,255,255,0.05));
    min-height: 104px;
}

.kpi .k {
    font-size: 14px;
    color: rgba(255,255,255,0.88);
}

.kpi .v {
    font-size: 28px;
    font-weight: 950;
    margin-top: 6px;
    color: rgba(255,255,255,0.99);
}

.kpi-small {
    min-height: 86px !important;
    padding: 10px 10px !important;
    border-radius: 14px !important;
}

.kpi-small .k {
    font-size: 12px !important;
    line-height: 1.25 !important;
}

.kpi-small .v {
    font-size: 18px !important;
    margin-top: 4px !important;
    line-height: 1.2 !important;
}

.tbl {
    width: 100%;
    border-collapse: collapse;
    overflow: hidden;
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,0.14);
    table-layout: fixed;
}

.tbl th, .tbl td {
    word-break: break-word;
    overflow-wrap: anywhere;
    white-space: normal;
}

.tbl th {
    padding: 13px;
    background: rgba(255,255,255,0.10);
    color: rgba(255,255,255,0.96);
    font-weight: 950;
    font-size: 15px;
}

.tbl td {
    padding: 13px;
    background: rgba(255,255,255,0.06);
    color: rgba(255,255,255,0.94);
    font-size: 15px;
    line-height: 1.65;
}

.stButton > button {
    border-radius: 16px !important;
    font-weight: 950 !important;
    border: 1px solid rgba(255,255,255,0.20) !important;
    background: linear-gradient(90deg, rgba(76,201,240,0.88), rgba(247,37,133,0.78), rgba(114,9,183,0.78)) !important;
    color: rgba(255,255,255,0.98) !important;
    box-shadow: 0 12px 30px rgba(0,0,0,0.30);
}

.stDownloadButton > button {
    border-radius: 16px !important;
    font-weight: 950 !important;
    border: 1px solid rgba(255,255,255,0.20) !important;
    background: linear-gradient(90deg, rgba(249,199,79,0.92), rgba(144,190,109,0.82), rgba(76,201,240,0.82)) !important;
    color: #0b1220 !important;
    box-shadow: 0 12px 30px rgba(0,0,0,0.30);
}

.doctor-sticker {
    position: absolute;
    right: 10px;
    top: 10px;
    width: 88px;
    height: 88px;
    opacity: 0.22;
    pointer-events: none;
    background-size: contain;
    background-repeat: no-repeat;
    filter: drop-shadow(0 10px 18px rgba(0,0,0,0.55));
    background-image: url("data:image/svg+xml;utf8,\
<svg xmlns='http://www.w3.org/2000/svg' width='140' height='140' viewBox='0 0 140 140'>\
<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>\
<stop offset='0' stop-color='%234cc9f0'/><stop offset='1' stop-color='%23f72585'/>\
</linearGradient></defs>\
<circle cx='70' cy='70' r='62' fill='rgba(255,255,255,0.08)' stroke='rgba(255,255,255,0.22)' stroke-width='3'/>\
<circle cx='70' cy='52' r='22' fill='rgba(255,255,255,0.22)'/>\
<path d='M30 120 C36 92, 54 80, 70 80 C86 80, 104 92, 110 120' fill='rgba(255,255,255,0.16)'/>\
<path d='M58 50 h24 v6 h-24z' fill='url(%23g)'/>\
<path d='M67 39 h6 v28 h-6z' fill='url(%23g)'/>\
</svg>");
}

.flying-text {
    position: fixed;
    left: -60%;
    top: 82%;
    z-index: 0;
    pointer-events: none;
    opacity: 0.55;
    font-weight: 950;
    font-size: 28px;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: rgba(255,255,255,0.92);
    text-shadow: 0 0 10px rgba(255,255,255,0.28), 0 0 26px rgba(76,201,240,0.22);
    white-space: nowrap;
    animation: flyText 14s linear infinite;
}

@keyframes flyText {
    0%   { transform: translate(-20vw, 20vh) rotate(-10deg); }
    100% { transform: translate(160vw, -120vh) rotate(-10deg); }
}

.footer-bold {
    font-weight: 950;
    font-size: 14px;
    color: rgba(255,255,255,0.94);
    text-shadow: 0 0 10px rgba(255,255,255,0.22);
}
</style>

<div class="bci-bg"></div>
<div class="orb one"></div>
<div class="orb two"></div>
<div class="orb three"></div>
<div class="flying-text" aria-hidden="true">BCI MENTAL STABILITY BETWEEN WORKING MEN AND WOMEN</div>
""",
    unsafe_allow_html=True,
)


# =========================
# UTIL
# =========================
def load_config(path: str) -> dict:
    if not path or not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def compute_mental_score(df: pd.DataFrame, cfg: dict) -> pd.Series:
    if "mental_score" in df.columns and pd.api.types.is_numeric_dtype(df["mental_score"]):
        return df["mental_score"].astype(float).clip(0, 100)

    score_cols = cfg.get("score_features", None)
    if score_cols:
        cols = [c for c in score_cols if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]
    else:
        exclude = {"label", "target", "class", "y", "gender", "sex", "name", "id", "subject", "trial"}
        cols = [
            c for c in df.columns
            if pd.api.types.is_numeric_dtype(df[c]) and c.strip().lower() not in exclude
        ]

    if len(cols) == 0:
        numeric_guess = []
        for c in df.columns:
            if c.strip().lower() in {"gender", "sex", "label", "target", "class", "y"}:
                continue
            s = pd.to_numeric(df[c], errors="coerce")
            if s.notna().mean() > 0.6:
                df[c] = s
                numeric_guess.append(c)
        cols = numeric_guess

    if len(cols) == 0:
        return pd.Series([50.0] * len(df), index=df.index)

    X = df[cols].astype(float).replace([np.inf, -np.inf], np.nan)
    X = X.fillna(X.median(numeric_only=True))
    z = (X - X.mean()) / (X.std(ddof=0) + 1e-9)
    mental_score = z.mean(axis=1)

    mn, mx = float(mental_score.min()), float(mental_score.max())
    if abs(mx - mn) < 1e-9:
        return pd.Series([50.0] * len(df), index=df.index)

    scaled = (mental_score - mn) / (mx - mn) * 100.0
    return scaled.clip(0, 100)


def get_fixed_threshold(cfg: dict, score_series: pd.Series):
    """
    STRICT MODE:
    Use ONLY the fixed trained threshold from config.json.
    No mean/std required.
    """

    if "threshold" not in cfg:
        raise ValueError("❌ 'threshold' not found in config.json")

    threshold = float(cfg["threshold"])

    # These are optional stats (only for display, not for threshold)
    m = float(score_series.mean())
    s = float(score_series.std(ddof=0))

    return threshold, m, s, "trained(config)"

def stability_label(score: float, threshold: float) -> str:
    return "Stable" if float(score) >= float(threshold) else "Unstable"


def normalize_gender_series(s: pd.Series) -> pd.Series:
    s2 = s.astype(str).str.strip().str.lower()
    return s2.replace({"m": "male", "f": "female", "man": "male", "woman": "female"})


def fig_to_png_bytes(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def generate_hospital_pdf(
    patient_info: dict,
    meta: dict,
    findings: list[str],
    chart_pngs: list[bytes],
    header_image_path: str,
) -> bytes:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 1.2 * cm

    # TOP IMAGE
    if os.path.exists(header_image_path):
        try:
            img = ImageReader(header_image_path)
            c.drawImage(
                img,
                1.7 * cm,
                y - 5.2 * cm,
                width=width - 3.4 * cm,
                height=4.7 * cm,
                preserveAspectRatio=True,
                mask="auto"
            )
            y -= 5.6 * cm
        except Exception:
            y -= 0.3 * cm

    # TITLE
    c.setFillColorRGB(0.04, 0.07, 0.13)
    c.roundRect(1.7 * cm, y - 1.45 * cm, width - 3.4 * cm, 1.2 * cm, 10, stroke=0, fill=1)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 15)
    c.drawString(2.1 * cm, y - 0.85 * cm, "Mental Health Assessment & BCI Stability Report")
    y -= 2.0 * cm

    # STUDENT INFO
    c.setFillColorRGB(0, 0, 0)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.8 * cm, y, "Student Information")
    y -= 0.6 * cm

    c.setFont("Helvetica", 9)
    patient_lines = [
        f"Name: {patient_info.get('name', '')}",
        f"Roll Number: {patient_info.get('rollno', '')}",
        f"Age: {patient_info.get('age', '')}",
        f"Email: {patient_info.get('email', '')}",
        f"Date of Birth: {patient_info.get('dob', '')}",
        f"Phone Number: {patient_info.get('phone', '')}",
        f"Emergency Contact: {patient_info.get('emergency_contact', '')}",
    ]

    for line in patient_lines:
        if y < 3.0 * cm:
            c.showPage()
            y = height - 2.0 * cm
            c.setFont("Helvetica", 9)
        c.drawString(1.8 * cm, y, str(line)[:120])
        y -= 0.45 * cm

    y -= 0.15 * cm

    # DATASET SUMMARY
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.8 * cm, y, "Dataset / AI Summary")
    y -= 0.6 * cm

    c.setFont("Helvetica", 9)
    for k, v in meta.items():
        if y < 3.0 * cm:
            c.showPage()
            y = height - 2.0 * cm
            c.setFont("Helvetica", 9)
        c.drawString(1.8 * cm, y, f"{k}: {v}")
        y -= 0.45 * cm

    y -= 0.15 * cm

    # KEY FINDINGS
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.8 * cm, y, "Key Findings")
    y -= 0.6 * cm

    c.setFont("Helvetica", 9)
    for line in findings:
        if y < 3.0 * cm:
            c.showPage()
            y = height - 2.0 * cm
            c.setFont("Helvetica", 9)
        c.drawString(1.8 * cm, y, f"• {line}"[:120])
        y -= 0.45 * cm

    y -= 0.20 * cm

    # CHARTS
    c.setFont("Helvetica-Bold", 11)
    c.drawString(1.8 * cm, y, "Charts")
    y -= 0.55 * cm

    img_w = width - 3.6 * cm
    img_h = 6.0 * cm

    for png in chart_pngs:
        if y - img_h < 2.2 * cm:
            c.showPage()
            y = height - 2.0 * cm
            c.setFont("Helvetica-Bold", 11)
            c.drawString(1.8 * cm, y, "Charts (continued)")
            y -= 0.55 * cm

        img = ImageReader(io.BytesIO(png))
        c.drawImage(
            img,
            1.8 * cm,
            y - img_h,
            width=img_w,
            height=img_h,
            preserveAspectRatio=True,
            mask="auto"
        )
        y -= (img_h + 0.5 * cm)

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.getvalue()


def get_df_from_upload(uploaded_file) -> pd.DataFrame:
    df0 = pd.read_csv(uploaded_file)
    df0.columns = [c.strip() for c in df0.columns]
    return df0


# =========================
# SESSION INIT
# =========================
if "page" not in st.session_state:
    st.session_state.page = "Home"
if "threshold_fixed" not in st.session_state:
    st.session_state.threshold_fixed = float(cfg["threshold"])

if "thr_meta" not in st.session_state:
    st.session_state.thr_meta = {
        "src": "trained_model_config",
        "mean": cfg.get("mean", None),
        "std": cfg.get("std", None),
    }
if "patient_info" not in st.session_state:
    st.session_state.patient_info = {}
if "df" not in st.session_state:
    st.session_state.df = None

CONFIG_PATH = "artifacts/config.json"
HEADER_IMAGE_PATH = "/mnt/data/92464126-4f38-40b9-8198-f41e8759435a.png"
cfg = load_config(CONFIG_PATH)


# =========================
# TITLE
# =========================
st.markdown(
    """
<div class="layer" style="width:100%;">
  <div class="fullbox-title" style="width:100%;">
    <div class="title-big">BCI EEG MENTAL STABILITY DASHBOARD</div>
    <div class="title-sub">
      Prize UI • Fixed Threshold (mean − std) • Men vs Women Insights • Clinical PDF Report
    </div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)


# =========================
# SIDEBAR
# =========================
with st.sidebar:
    st.markdown("<div class='sidebar-title'>Navigation</div>", unsafe_allow_html=True)
    st.session_state.page = st.radio(
        "Go to",
        ["Home", "Analysis"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("<div class='sidebar-title'>Animations</div>", unsafe_allow_html=True)
    show_anim = st.toggle("Enable Lottie", value=True)

    if show_anim:
        render_lottie(LOTTIE_ORBIT, height=230, key="sidebar_orbit_one")

    st.markdown(
        "<div class='sidebar-sub'>"
        "• Use Home to upload CSV.<br/>"
        "• Use Analysis to view results.<br/>"
        "• Use Report Form to enter final details and download report."
        "</div>",
        unsafe_allow_html=True,
    )


# =========================
# HOME PAGE
# =========================
if st.session_state.page == "Home":
    left, center, right = st.columns([1.05, 1.35, 1.05], vertical_alignment="top")

    with left:
        st.markdown("<div class='layer card glass' style='position:relative;'>", unsafe_allow_html=True)
        st.markdown("<div class='glow-h'>How to use</div>", unsafe_allow_html=True)

        steps = [
            ("① Upload CSV", "EEG dataset (numeric EEG + Gender optional)."),
            ("② Auto MSI", "MSI (0–100) computed from EEG numeric features using normalization."),
            ("③ Fixed Threshold", "threshold = mean(MSI) − std(MSI) (training preferred)."),
            ("④ Analyze", "Graphs + AI summary table + tips."),
            ("⑤ Fill Details", "Enter final details in Report Form."),
            ("⑥ Download PDF", "Get final report with image + details + analysis."),
        ]

        for t, d in steps:
            st.markdown(
                f"""
<div class="mini-box">
  <div class="mini-title">{t}</div>
  <div class="mini-desc">{d}</div>
</div>
""",
                unsafe_allow_html=True,
            )

        st.markdown("</div>", unsafe_allow_html=True)

    with center:
        st.markdown("<div class='layer card glass' style='position:relative;'>", unsafe_allow_html=True)
        st.markdown("<div class='glow-h'>Upload Dataset</div>", unsafe_allow_html=True)
        st.markdown(
            "<div class='glow-line'>Upload a CSV (numeric EEG + Gender male/female recommended).</div>",
            unsafe_allow_html=True,
        )

        st.markdown("<div class='uploadcsv-glow'>Upload CSV</div>", unsafe_allow_html=True)
        uploaded = st.file_uploader("", type=["csv"], label_visibility="collapsed")

        if uploaded is not None:
            try:
                df = get_df_from_upload(uploaded)
                st.session_state.df = df

                df["mental_score"] = compute_mental_score(df, cfg)
                thr, m, s, src = get_fixed_threshold(cfg, df["mental_score"])
                st.session_state.threshold_fixed = float(thr)
                st.session_state.thr_meta = {"mean": float(m), "std": float(s), "src": src}

                # ✅ ADD THIS LINE HERE
                st.info(f"🔒 Fixed Threshold (Trained): {thr:.2f}")

                thr_meta = st.session_state.thr_meta
                st.success(f"✅ Loaded ({df.shape[0]} rows × {df.shape[1]} cols)")

                k1, k2, k3 = st.columns(3)

                with k1:
                    st.markdown(
                        f"<div class='kpi'><div class='k'>Threshold</div><div class='v'>{st.session_state.threshold_fixed:.2f}</div>"
                        f"<div class='k'>source: {thr_meta['src']}</div></div>",
                        unsafe_allow_html=True,
                    )

                with k2:
                    st.markdown(
                        f"<div class='kpi'><div class='k'>Mean(MSI)</div><div class='v'>{thr_meta['mean']:.2f}</div></div>",
                        unsafe_allow_html=True,
                    )

                with k3:
                    st.markdown(
                        f"<div class='kpi'><div class='k'>Std(MSI)</div><div class='v'>{thr_meta['std']:.2f}</div></div>",
                        unsafe_allow_html=True,
                    )

            except Exception as e:
                st.error(f"❌ Could not read CSV: {e}")

        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='layer card glass' style='position:relative;'>", unsafe_allow_html=True)
        st.markdown("<div class='doctor-sticker' style='opacity:0.16;'></div>", unsafe_allow_html=True)

        st.markdown("<div class='glow-h'>BCI Highlights</div>", unsafe_allow_html=True)
        st.markdown(
            """
<div class="glow-line">
• <b>MSI</b> = normalized EEG score (0–100)<br/>
• <b>Fixed Threshold</b> = mean − std (training preferred)<br/>
• <b>Stable</b>: MSI ≥ threshold<br/>
• <b>Unstable</b>: MSI &lt; threshold<br/>
• <b>Gender Insights</b>: enabled if Gender/Sex exists
</div>
""",
            unsafe_allow_html=True,
        )

        st.markdown("</div>", unsafe_allow_html=True)


# =========================
# ANALYSIS PAGE
# =========================
elif st.session_state.page == "Analysis":
    if st.session_state.df is None:
        st.warning("No dataset loaded yet. Go to **Home** and upload your CSV.")
        st.stop()

    df = st.session_state.df.copy()
    cfg = load_config(CONFIG_PATH)
    df["mental_score"] = compute_mental_score(df, cfg)

    if st.session_state.threshold_fixed is None:
        thr, m, s, src = get_fixed_threshold(cfg, df["mental_score"])
        st.session_state.threshold_fixed = float(thr)
        st.session_state.thr_meta = {"mean": float(m), "std": float(s), "src": src}

    threshold = float(st.session_state.threshold_fixed)
    thr_meta = st.session_state.thr_meta

    gender_col = None
    for c in df.columns:
        if c.strip().lower() in {"gender", "sex"}:
            gender_col = c
            break

    df["stability"] = df["mental_score"].apply(lambda v: stability_label(v, threshold))

    if gender_col is not None:
        df["_gender_norm"] = normalize_gender_series(df[gender_col])
        men_df = df[df["_gender_norm"] == "male"].copy()
        women_df = df[df["_gender_norm"] == "female"].copy()
    else:
        df["_gender_norm"] = "unknown"
        men_df = df.iloc[0:0].copy()
        women_df = df.iloc[0:0].copy()

    total = len(df)
    stable_count = int((df["stability"] == "Stable").sum())
    unstable_count = total - stable_count
    stable_pct = (stable_count / total * 100.0) if total else 0.0
    men_stable_pct = float((men_df["stability"] == "Stable").mean() * 100.0) if len(men_df) else 0.0
    women_stable_pct = float((women_df["stability"] == "Stable").mean() * 100.0) if len(women_df) else 0.0

    row1, row2, row3, row4, row5, row6, row7 = st.columns([1, 1, 1, 1, 1, 1, 1], gap="small")

    with row1:
        st.markdown(
            f"<div class='kpi kpi-small'><div class='k'>Fixed Threshold</div><div class='v'>{threshold:.2f}</div></div>",
            unsafe_allow_html=True,
        )

    with row2:
        st.markdown(
            f"<div class='kpi kpi-small'><div class='k'>Records</div><div class='v'>{total}</div></div>",
            unsafe_allow_html=True,
        )

    with row3:
        st.markdown(
            f"<div class='kpi kpi-small'><div class='k'>Stable</div><div class='v'>{stable_count} ({stable_pct:.1f}%)</div></div>",
            unsafe_allow_html=True,
        )

    with row4:
        st.markdown(
            f"<div class='kpi kpi-small'><div class='k'>Unstable</div><div class='v'>{unstable_count} ({100 - stable_pct:.1f}%)</div></div>",
            unsafe_allow_html=True,
        )

    with row5:
        st.markdown(
            f"<div class='kpi kpi-small'><div class='k'>Men Stable %</div><div class='v'>{men_stable_pct:.1f}%</div></div>",
            unsafe_allow_html=True,
        )

    with row6:
        st.markdown(
            f"<div class='kpi kpi-small'><div class='k'>Women Stable %</div><div class='v'>{women_stable_pct:.1f}%</div></div>",
            unsafe_allow_html=True,
        )

    with row7:
        st.markdown(
            f"<div class='kpi kpi-small'><div class='k'>Stable Count</div><div class='v'>{stable_count}</div></div>",
            unsafe_allow_html=True,
        )

    st.markdown("<div class='layer card glass' style='position:relative; margin-top:0.9rem;'>", unsafe_allow_html=True)
    st.markdown("<div class='doctor-sticker' style='opacity:0.14;'></div>", unsafe_allow_html=True)
    st.markdown("<div class='glow-h'>AI Summary + Tips</div>", unsafe_allow_html=True)

    msi_mean = float(df["mental_score"].mean())
    overall_status = "Stable" if msi_mean >= threshold else "Unstable"

    if stable_pct >= 80:
        level = "GOOD"
    elif stable_pct >= 55:
        level = "MODERATE"
    else:
        level = "CRITICAL"

    if gender_col is not None and (len(men_df) + len(women_df)) > 0:
        men_mean = float(men_df["mental_score"].mean()) if len(men_df) else msi_mean
        women_mean = float(women_df["mental_score"].mean()) if len(women_df) else msi_mean
    else:
        men_mean, women_mean = None, None

    men_status = "Stable" if (men_mean is not None and men_mean >= threshold) else overall_status
    women_status = "Stable" if (women_mean is not None and women_mean >= threshold) else overall_status

    def tips_for(status: str, intensity: str) -> list[str]:
        if status == "Stable" and intensity == "GOOD":
            return [
                "Maintain 7–9 hours sleep daily.",
                "Hydration + balanced meals (protein + fruits).",
                "20–30 min light exercise (walking).",
                "2–5 min breathing for focus.",
                "Keep regular work breaks (20–20–20 rule).",
            ]
        if status == "Stable" and intensity == "MODERATE":
            return [
                "Improve sleep timing (fixed bedtime).",
                "Reduce screen before sleep (30–45 min).",
                "Daily sunlight 10–15 min.",
                "Add short meditation (5 min).",
                "Avoid overwork: take breaks every hour.",
            ]
        if intensity == "CRITICAL":
            return [
                "Stop late caffeine + reduce night screen time.",
                "Breathing: 4s inhale → 4s hold → 6s exhale (6 rounds).",
                "10–20 min walk + sunlight daily.",
                "Relaxation/meditation 10 min.",
                "If stress/anxiety persists, consult a professional.",
            ]
        return [
            "Reduce late caffeine + improve sleep routine.",
            "Breathing: 4–4–6 pattern (5 rounds).",
            "Short walk + stretching daily.",
            "Reduce workload, take frequent breaks.",
            "Talk to someone if mood stays low.",
        ]

    def bullets(items):
        return "<br/>".join([f"• {x}" for x in items])

    csum, ctips = st.columns([1.2, 1], gap="small")

    with csum:
        st.markdown(
            f"""
<table class="tbl">
  <tr>
    <th style="width:40%;">AI Summary</th>
    <th style="width:60%;">Details</th>
  </tr>
  <tr>
    <td><b>Dataset MSI</b></td>
    <td>Average MSI: <b>{msi_mean:.2f}</b> (0–100)</td>
  </tr>
  <tr>
    <td><b>Fixed Threshold</b></td>
    <td>
      Threshold: <b>{threshold:.2f}</b> = mean − std<br/>
      Source: <b>{thr_meta['src']}</b> (mean={thr_meta['mean']:.2f}, std={thr_meta['std']:.2f})
    </td>
  </tr>
  <tr>
    <td><b>Overall Stability</b></td>
    <td>
      Stable: <b>{stable_count}</b> ({stable_pct:.1f}%)<br/>
      Unstable: <b>{unstable_count}</b> ({100 - stable_pct:.1f}%)
    </td>
  </tr>
  <tr>
    <td><b>Overall Result</b></td>
    <td><b>{overall_status}</b> (Level: <b>{level}</b>)</td>
  </tr>
  <tr>
    <td><b>Gender Insight</b></td>
    <td>
      {("Men mean MSI: <b>" + str(round(men_mean, 2)) + "</b> | Women mean MSI: <b>" + str(round(women_mean, 2)) + "</b>") if men_mean is not None else "Gender/Sex not detected."}
    </td>
  </tr>
</table>
""",
            unsafe_allow_html=True,
        )

    with ctips:
        st.markdown(
            f"""
<table class="tbl">
  <tr>
    <th>Men Tips (<b>{men_status}</b>)</th>
    <th>Women Tips (<b>{women_status}</b>)</th>
  </tr>
  <tr>
    <td>{bullets(tips_for(men_status, level))}</td>
    <td>{bullets(tips_for(women_status, level))}</td>
  </tr>
</table>
""",
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='layer card glass' style='position:relative; margin-top:0.9rem;'>", unsafe_allow_html=True)
    st.markdown("<div class='doctor-sticker' style='opacity:0.14;'></div>", unsafe_allow_html=True)
    st.markdown("<div class='glow-h'>Graphs</div>", unsafe_allow_html=True)

    g1, g2, g3 = st.columns([1, 1, 1], gap="small")

    with g1:
        fig_pie = plt.figure(figsize=(3.6, 2.8))
        plt.pie([stable_count, unstable_count], labels=["Stable", "Unstable"], autopct="%1.0f%%", startangle=90)
        plt.title("Overall Stability")
        st.pyplot(fig_pie, use_container_width=True)

    with g2:
        if gender_col is not None:
            men_pct = float((men_df["stability"] == "Stable").mean() * 100.0) if len(men_df) else 0.0
            women_pct = float((women_df["stability"] == "Stable").mean() * 100.0) if len(women_df) else 0.0

            fig_bar = plt.figure(figsize=(3.8, 2.8))
            plt.bar(["Men", "Women"], [men_pct, women_pct])
            plt.ylim(0, 100)
            plt.ylabel("Stable %")
            plt.title("Men vs Women")
            st.pyplot(fig_bar, use_container_width=True)
        else:
            st.info("Add Gender/Sex column for Men vs Women bar chart.")

    with g3:
        fig_trend = plt.figure(figsize=(4.0, 2.8))
        plt.plot(df["mental_score"].head(60).values)
        plt.axhline(threshold, linestyle="--", label=f"Threshold {threshold:.2f}")
        plt.title("MSI Trend (first 60)")
        plt.xlabel("Index")
        plt.ylabel("MSI")
        plt.legend()
        st.pyplot(fig_trend, use_container_width=True)

    st.markdown("</div>", unsafe_allow_html=True)
    # =========================
# =========================
# =========================
# DATASET AUTH SECTION
# =========================
st.markdown("<div class='layer card glass' style='margin-top:1rem;'>", unsafe_allow_html=True)

st.markdown("<div class='glow-h'>Dataset Authentication</div>", unsafe_allow_html=True)

# ===== CENTER ALIGN FORM =====
col1, col2, col3 = st.columns([1, 1.2, 1])

with col2:
    st.markdown("<div class='glow-h' style='font-size:16px;'>Dataset Number</div>", unsafe_allow_html=True)
    dataset_no = st.text_input("", key="dataset_no_input")

    st.markdown("<div class='glow-h' style='font-size:16px;'>Password</div>", unsafe_allow_html=True)
    password = st.text_input("", type="password", key="password_input")

    st.markdown("<br>", unsafe_allow_html=True)

    # ✅ SINGLE CENTER BUTTON (NORMAL SIZE)
    enter_clicked = st.button("🔓 Enter")

# ===== HARD CODE CREDENTIALS =====
VALID_DATASETS = st.secrets["auth"]

# ===== SESSION STATE =====
if "auth_success" not in st.session_state:
    st.session_state.auth_success = False

# ===== VALIDATION =====
if enter_clicked:
    if dataset_no in VALID_DATASETS and password == VALID_DATASETS[dataset_no]:
        st.session_state.auth_success = True
        st.success("✅ Access Granted")
    else:
        st.session_state.auth_success = False
        st.error("❌ Invalid Dataset Number or Password")

# ===== SUCCESS ACTION =====
if st.session_state.auth_success:
    st.success("✅ Access Granted")

    # ---- Charts ----
    fig_pie2 = plt.figure(figsize=(4.0, 3.0))
    plt.pie([stable_count, unstable_count], labels=["Stable", "Unstable"], autopct="%1.0f%%", startangle=90)
    plt.title("Overall Stability")
    pie_png = fig_to_png_bytes(fig_pie2)

    chart_pngs = [pie_png]

    if gender_col is not None:
        men_pct = float((men_df["stability"] == "Stable").mean() * 100.0) if len(men_df) else 0.0
        women_pct = float((women_df["stability"] == "Stable").mean() * 100.0) if len(women_df) else 0.0

        fig_bar2 = plt.figure(figsize=(4.0, 3.0))
        plt.bar(["Men", "Women"], [men_pct, women_pct])
        plt.ylim(0, 100)
        plt.title("Men vs Women")
        bar_png2 = fig_to_png_bytes(fig_bar2)
        chart_pngs.append(bar_png2)

    fig_trend2 = plt.figure(figsize=(4.0, 3.0))
    plt.plot(df["mental_score"].head(60).values)
    plt.axhline(threshold, linestyle="--")
    plt.title("MSI Trend")
    trend_png2 = fig_to_png_bytes(fig_trend2)
    chart_pngs.append(trend_png2)

    # ---- Meta ----
    meta = {
        "Report Time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Records": str(total),
        "Threshold": f"{threshold:.2f}",
        "Stable / Unstable": f"{stable_count} / {unstable_count}",
        "Overall Status": overall_status,
        "Men Stable Level": men_status,
        "Women Stable Level": women_status,
    }

    findings = [
        f"Overall stability: {stable_pct:.1f}%",
        f"Threshold used: {threshold:.2f}",
        f"Men Level: {men_status}",
        f"Women Level: {women_status}",
    ]

    pdf_bytes = generate_hospital_pdf(
        patient_info=st.session_state.get("patient_info", {}),
        meta=meta,
        findings=findings,
        chart_pngs=chart_pngs,
        header_image_path=HEADER_IMAGE_PATH,
    )

    # ✅ DOWNLOAD BUTTON
    st.download_button(
        "⬇️ Download Secure Report",
        data=pdf_bytes,
        file_name="BCI_Report.pdf",
        mime="application/pdf",
    )

st.markdown("</div>", unsafe_allow_html=True)
