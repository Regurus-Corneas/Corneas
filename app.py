# app.py
# Secure-Focus — v3.0 Clean Professional Dashboard

import streamlit as st
import cv2
import numpy as np
from PIL import Image
from utils.detector import SecureFocusDetector, WHITELIST

st.set_page_config(
    page_title="Secure-Focus",
    page_icon="",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    background: #F2F2F0 !important;
    font-family: 'DM Sans', sans-serif !important;
    overflow: hidden !important;
}

[data-testid="stMainBlockContainer"] {
    padding: 0 !important;
    max-width: 100% !important;
}

section[data-testid="stSidebar"]  { display: none !important; }
[data-testid="stHeader"]          { display: none !important; }
[data-testid="stToolbar"]         { display: none !important; }
[data-testid="stDecoration"]      { display: none !important; }
[data-testid="stStatusWidget"]    { display: none !important; }
footer                            { display: none !important; }
#MainMenu                         { display: none !important; }

/* ── TOP BAR ── */
.sf-topbar {
    position: fixed;
    top: 0; left: 0; right: 0;
    height: 52px;
    background: #FFFFFF;
    border-bottom: 1px solid #E4E4E2;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 24px;
    z-index: 1000;
}
.sf-logo {
    display: flex;
    align-items: center;
    gap: 10px;
}
.sf-logo-mark {
    width: 26px; height: 26px;
    background: #111111;
    border-radius: 5px;
    display: flex; align-items: center; justify-content: center;
}
.sf-logo-text {
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.14em;
    color: #111111;
    text-transform: uppercase;
}
.sf-logo-sub {
    font-size: 10px;
    color: #AAAAAA;
    letter-spacing: 0.05em;
}
.sf-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border-radius: 20px;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.sf-status-pill.active  { background:#EDFAF3; color:#1A8F52; border:1px solid #B4E8CE; }
.sf-status-pill.inactive{ background:#F5F5F5; color:#999999; border:1px solid #E0E0E0; }
.sf-dot { width:6px; height:6px; border-radius:50%; background:currentColor; }
.sf-dot.pulse { animation: blink 1.8s ease-in-out infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.25} }

/* ── BODY (below topbar) ── */
.sf-body {
    position: fixed;
    top: 52px; left: 0; right: 0; bottom: 0;
    display: flex;
}

/* ── FEED ── */
.sf-feed {
    flex: 1;
    background: #1C1C1C;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
}
.sf-feed-placeholder {
    text-align: center;
}
.sf-feed-placeholder p {
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #3A3A3A;
    margin-top: 14px;
}
.sf-feed-placeholder span {
    font-size: 11px;
    color: #2A2A2A;
    letter-spacing: 0.05em;
    font-family: 'DM Sans', sans-serif;
}

/* ── RIGHT PANEL ── */
.sf-panel {
    width: 280px;
    min-width: 280px;
    background: #FFFFFF;
    border-left: 1px solid #E4E4E2;
    display: flex;
    flex-direction: column;
    overflow-y: auto;
    overflow-x: hidden;
}
.sf-panel::-webkit-scrollbar { width: 3px; }
.sf-panel::-webkit-scrollbar-thumb { background: #E8E8E6; }

.sf-sec {
    padding: 16px 16px 14px;
    border-bottom: 1px solid #F0F0EE;
}
.sf-sec-label {
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #BBBBBB;
    margin-bottom: 12px;
    font-family: 'DM Sans', sans-serif;
}

/* metrics */
.sf-metrics { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 8px; }
.sf-metric {
    background: #F8F8F6;
    border: 1px solid #EEEEEC;
    border-radius: 7px;
    padding: 10px 12px;
}
.sf-metric-val {
    font-family: 'DM Mono', monospace;
    font-size: 20px;
    font-weight: 500;
    color: #111111;
    line-height: 1;
}
.sf-metric-val.red { color: #C83232; }
.sf-metric-lbl {
    font-size: 9px;
    color: #BBBBBB;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-top: 4px;
    font-family: 'DM Sans', sans-serif;
}
.sf-metric-full {
    background: #F8F8F6;
    border: 1px solid #EEEEEC;
    border-radius: 7px;
    padding: 10px 12px;
}

/* detection list */
.sf-det-scroll {
    flex: 1;
    overflow-y: auto;
    padding: 10px 16px 14px;
    min-height: 0;
}
.sf-det-scroll::-webkit-scrollbar { width: 2px; }
.sf-det-scroll::-webkit-scrollbar-thumb { background: #EEEEEC; }

.sf-det {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 7px 9px;
    border-radius: 5px;
    margin-bottom: 3px;
    border: 1px solid transparent;
}
.sf-det.known   { background:#F6FAF7; border-color:#DFF0E5; }
.sf-det.unknown { background:#FDF6F6; border-color:#F0DEDE; }
.sf-det-name {
    font-size: 11px;
    font-weight: 500;
    color: #222222;
    letter-spacing: 0.02em;
    font-family: 'DM Sans', sans-serif;
}
.sf-det.unknown .sf-det-name { color: #B83030; }
.sf-det-pct {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    color: #BBBBBB;
}
.sf-empty {
    text-align: center;
    padding: 20px 0;
    font-size: 10px;
    color: #CCCCCC;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    font-family: 'DM Sans', sans-serif;
}

/* whitelist tags */
.sf-tags { display: flex; flex-wrap: wrap; gap: 4px; }
.sf-tag {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: #777777;
    background: #F4F4F2;
    border: 1px solid #E8E8E6;
    border-radius: 3px;
    padding: 3px 6px;
}

/* ── Streamlit widget overrides ── */
div[data-testid="stSlider"] {
    padding: 0 !important;
}
div[data-testid="stSlider"] label p {
    font-size: 9px !important;
    font-weight: 600 !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    color: #BBBBBB !important;
    font-family: 'DM Sans', sans-serif !important;
}
div[data-testid="stSlider"] [data-testid="stTickBar"] { display: none !important; }

div[data-testid="stToggle"] {
    padding: 0 !important;
    margin: 0 !important;
}
div[data-testid="stToggle"] label p {
    font-size: 11px !important;
    color: #555555 !important;
    font-family: 'DM Sans', sans-serif !important;
}

[data-testid="stColumns"] {
    gap: 8px !important;
    margin: 0 !important;
}
[data-testid="column"] {
    padding: 0 !important;
}

div[data-testid="stButton"] button {
    font-family: 'DM Mono', monospace !important;
    font-size: 10px !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    border-radius: 5px !important;
    height: 36px !important;
    font-weight: 500 !important;
    width: 100% !important;
}

/* Feed image fills the dark area */
[data-testid="stImage"] {
    width: 100% !important;
    height: 100% !important;
    line-height: 0 !important;
}
[data-testid="stImage"] img {
    width: 100% !important;
    height: 100% !important;
    object-fit: contain !important;
    display: block !important;
}

/* Column layout wrappers */
[data-testid="stHorizontalBlock"] {
    gap: 0 !important;
    padding: 0 !important;
    align-items: stretch !important;
}
[data-testid="stHorizontalBlock"] > [data-testid="column"]:first-child {
    background: #1C1C1C;
}
[data-testid="stHorizontalBlock"] > [data-testid="column"]:last-child {
    background: #FFFFFF;
    border-left: 1px solid #E4E4E2;
    max-width: 280px !important;
    min-width: 280px !important;
}
</style>
""", unsafe_allow_html=True)

# ── SESSION STATE ──
for key, val in [("running", False), ("detector", None), ("total_detections", 0), ("unknown_count", 0)]:
    if key not in st.session_state:
        st.session_state[key] = val

# ── TOP BAR ──
status_class = "active" if st.session_state.running else "inactive"
status_label = "Live" if st.session_state.running else "Standby"
dot_class    = "sf-dot pulse" if st.session_state.running else "sf-dot"

st.markdown(f"""
<div class="sf-topbar">
    <div class="sf-logo">
        <div class="sf-logo-mark">
            <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
                <rect x="1" y="1" width="5" height="5" rx="1" fill="white"/>
                <rect x="8" y="1" width="5" height="5" rx="1" fill="white" opacity="0.5"/>
                <rect x="1" y="8" width="5" height="5" rx="1" fill="white" opacity="0.5"/>
                <rect x="8" y="8" width="5" height="5" rx="1" fill="white" opacity="0.3"/>
            </svg>
        </div>
        <div>
            <div class="sf-logo-text">Secure-Focus</div>
            <div class="sf-logo-sub">Object Detection System</div>
        </div>
    </div>
    <span class="sf-status-pill {status_class}">
        <span class="{dot_class}"></span>
        {status_label}
    </span>
</div>
""", unsafe_allow_html=True)

# ── COLUMNS ──
feed_col, panel_col = st.columns([4, 1], gap="small")

# ── PANEL ──
with panel_col:
    # Controls
    st.markdown('<div class="sf-sec"><div class="sf-sec-label">Controls</div>', unsafe_allow_html=True)
    confidence   = st.slider("Threshold", 0.10, 0.95, 0.40, 0.05)
    show_unknown = st.toggle("Show unknown objects", value=True)
    c1, c2 = st.columns(2)
    with c1:
        start_btn = st.button("Start", use_container_width=True, type="primary")
    with c2:
        stop_btn = st.button("Stop", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    if start_btn:
        st.session_state.running = True
        st.session_state.total_detections = 0
        st.session_state.unknown_count = 0
        if st.session_state.detector is None:
            st.session_state.detector = SecureFocusDetector(
                model_path="yolov8m.pt",
                confidence=confidence
            )
    if stop_btn:
        st.session_state.running = False

    # Analytics
    t = st.session_state.total_detections
    u = st.session_state.unknown_count
    c = f"{int(confidence*100)}%" if st.session_state.running else "--"

    st.markdown(f"""
    <div class="sf-sec">
        <div class="sf-sec-label">Session Analytics</div>
        <div class="sf-metrics">
            <div class="sf-metric">
                <div class="sf-metric-val">{t}</div>
                <div class="sf-metric-lbl">Detections</div>
            </div>
            <div class="sf-metric">
                <div class="sf-metric-val red">{u}</div>
                <div class="sf-metric-lbl">Unknown</div>
            </div>
        </div>
        <div class="sf-metric-full">
            <div class="sf-metric-val">{c}</div>
            <div class="sf-metric-lbl">Confidence Threshold</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Whitelist
    tags = "".join([f'<span class="sf-tag">{o}</span>' for o in WHITELIST])
    st.markdown(f"""
    <div class="sf-sec">
        <div class="sf-sec-label">Whitelist</div>
        <div class="sf-tags">{tags}</div>
    </div>
    """, unsafe_allow_html=True)

    # Live detections
    st.markdown('<div class="sf-sec"><div class="sf-sec-label">Live Detections</div>', unsafe_allow_html=True)
    detections_ph = st.empty()
    detections_ph.markdown('<div class="sf-empty">Feed inactive</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── FEED ──
with feed_col:
    feed_ph = st.empty()
    if not st.session_state.running:
        feed_ph.markdown("""
        <div style="
            background:#1C1C1C;
            height:calc(100vh - 52px);
            display:flex;
            flex-direction:column;
            align-items:center;
            justify-content:center;
            gap:10px;
        ">
            <svg width="36" height="36" viewBox="0 0 36 36" fill="none">
                <circle cx="18" cy="18" r="17" stroke="#2E2E2E" stroke-width="1.5"/>
                <circle cx="18" cy="18" r="7"  stroke="#2E2E2E" stroke-width="1.5"/>
                <circle cx="18" cy="18" r="2"  fill="#2E2E2E"/>
                <line x1="18" y1="1"  x2="18" y2="6"  stroke="#2E2E2E" stroke-width="1.5"/>
                <line x1="18" y1="30" x2="18" y2="35" stroke="#2E2E2E" stroke-width="1.5"/>
                <line x1="1"  y1="18" x2="6"  y2="18" stroke="#2E2E2E" stroke-width="1.5"/>
                <line x1="30" y1="18" x2="35" y2="18" stroke="#2E2E2E" stroke-width="1.5"/>
            </svg>
            <p style="font-family:'DM Mono',monospace;font-size:10px;letter-spacing:0.16em;text-transform:uppercase;color:#2E2E2E;margin:0;">
                Feed Inactive
            </p>
            <p style="font-family:'DM Sans',sans-serif;font-size:11px;color:#252525;margin:0;">
                Press Start to begin
            </p>
        </div>
        """, unsafe_allow_html=True)

# ── DETECTION LOOP ──
if st.session_state.running and st.session_state.detector is not None:
    st.session_state.detector.set_confidence(confidence)
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        st.error("Cannot access camera.")
        st.session_state.running = False
    else:
        frame_count = 0
        while st.session_state.running:
            ret, frame = cap.read()
            if not ret:
                break

            annotated, detections = st.session_state.detector.process_frame(
                frame, show_unknown=show_unknown
            )

            frame_count += 1
            if frame_count % 10 == 0:
                st.session_state.total_detections += len(detections)
                st.session_state.unknown_count    += sum(1 for d in detections if d["unknown"])

            rgb = cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB)
            feed_ph.image(Image.fromarray(rgb), use_container_width=True)

            if detections:
                html = ""
                for d in detections[:10]:
                    cls  = "unknown" if d["unknown"] else "known"
                    name = d["label"].title()
                    pct  = int(d["confidence"] * 100)
                    html += f'<div class="sf-det {cls}"><span class="sf-det-name">{name}</span><span class="sf-det-pct">{pct}%</span></div>'
                detections_ph.markdown(html, unsafe_allow_html=True)
            else:
                detections_ph.markdown('<div class="sf-empty">Nothing detected</div>', unsafe_allow_html=True)

        cap.release()