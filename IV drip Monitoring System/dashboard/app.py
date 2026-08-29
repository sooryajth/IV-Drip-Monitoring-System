import streamlit as st
import requests
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

matplotlib.rcParams["font.family"] = "sans-serif"
matplotlib.rcParams["font.sans-serif"] = ["Inter", "DejaVu Sans", "Arial"]


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="IV Drip Monitor",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# ICONS — small inline SVGs (lucide-style), white stroke
# =====================================================

def icon(path_svg, size=16, color="#ffffff", stroke_width=2.2):
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="{stroke_width}" stroke-linecap="round" '
        f'stroke-linejoin="round">{path_svg}</svg>'
    )

ICON_DROPLET  = '<path d="M12 2.7l5.6 6.2a7.8 7.8 0 1 1-11.2 0z"/>'
ICON_ZAP      = '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>'
ICON_ACTIVITY = '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>'
ICON_CHECK    = '<polyline points="20 6 9 17 4 12"/>'
ICON_ALERT    = ('<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h16.9a2 2 0 0 0 '
                  '1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>'
                  '<line x1="12" y1="9" x2="12" y2="13"/>'
                  '<line x1="12" y1="17" x2="12.01" y2="17"/>')
ICON_INFO     = ('<circle cx="12" cy="12" r="10"/>'
                  '<line x1="12" y1="16" x2="12" y2="12"/>'
                  '<line x1="12" y1="8" x2="12.01" y2="8"/>')
ICON_PLAY     = '<polygon points="6 4 20 12 6 20 6 4"/>'


# =====================================================
# STYLES
# =====================================================

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">

<style>

:root {
    --bg:            #0a0c11;
    --surface:       #12151c;
    --surface-2:     #171b23;
    --border:        rgba(255,255,255,0.07);
    --border-soft:   rgba(255,255,255,0.05);
    --text-primary:  #f5f6f8;
    --text-secondary:#a4abb8;
    --text-muted:    #5f6673;

    --blue:          #3d63f5;
    --blue-soft:     rgba(61,99,245,0.14);
    --title-blue:    #5b9dfd;

    --purple:        #8b5cf6;
    --purple-soft:   rgba(139,92,246,0.14);

    --green:         #22c55e;
    --green-strong:  #16a34a;
    --green-soft:    rgba(34,197,94,0.12);

    --yellow:        #eab308;
    --yellow-soft:   rgba(234,179,8,0.12);

    --red:           #ef4444;
    --red-strong:    #dc2626;
    --red-soft:      rgba(239,68,68,0.12);

    --gray:          #6b7280;
    --gray-soft:     rgba(107,114,128,0.12);

    --radius-lg:     16px;
    --radius-md:     12px;
    --radius-sm:     10px;
}

html, body, [class*="css"] { font-family: 'Inter', -apple-system, sans-serif; }

header[data-testid="stHeader"] { background: transparent; }
header[data-testid="stHeader"] div[data-testid="stToolbar"] { display: none; }
header[data-testid="stHeader"] div[data-testid="stDecoration"] { display: none; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

/* sidebar always visible, fixed width - never collapsible */
section[data-testid="stSidebar"] {
    display: block !important;
    visibility: visible !important;
    transform: none !important;
    min-width: 280px !important;
    width: 280px !important;
    background-color: var(--bg) !important;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapseButton"] { display: none !important; }

.stApp { background: var(--bg); color: var(--text-primary); }

.block-container {
    padding-top: 1.6rem;
    padding-bottom: 2rem;
    max-width: 1300px;
}

hr, div[data-testid="stDivider"] { border-color: var(--border-soft) !important; }

/* ---------------- shared section title ---------------- */

.section-title {
    font-size: 12px;
    font-weight: 800;
    color: var(--title-blue);
    margin: 2px 0 12px 2px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

/* ---------------- Sidebar ---------------- */

section[data-testid="stSidebar"] .block-container { padding-top: 1.5rem; padding-left: 1.1rem; padding-right: 1.1rem; }

.side-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 26px;
}
.side-brand-icon {
    width: 30px; height: 30px;
    border-radius: 9px;
    background: var(--blue);
    display: flex; align-items: center; justify-content: center;
}
.side-brand-text { font-size: 15.5px; font-weight: 800; color: var(--text-primary); letter-spacing: -0.01em; }

section[data-testid="stSidebar"] label {
    color: var(--text-primary) !important;
    font-size: 13.5px !important;
    font-weight: 600 !important;
}

section[data-testid="stSidebar"] .stFileUploader section {
    background: var(--surface);
    border: 1px dashed var(--border);
    border-radius: var(--radius-md);
}

section[data-testid="stSidebar"] .stFileUploader ul li,
section[data-testid="stSidebar"] [data-testid="stFileUploaderFile"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
}

section[data-testid="stSidebar"] .stCaption, section[data-testid="stSidebar"] small {
    color: var(--text-muted) !important;
}

.about-card {
    margin-top: 24px;
    padding: 16px;
    border-radius: var(--radius-md);
    background: var(--surface);
    border: 1px solid var(--border);
}
.about-head {
    display: flex;
    align-items: center;
    gap: 9px;
    margin-bottom: 8px;
}
.about-icon {
    width: 24px; height: 24px;
    border-radius: 50%;
    background: var(--blue);
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
}
.about-title { font-size: 13.5px; font-weight: 700; color: var(--text-primary); }
.about-body { font-size: 12.5px; color: var(--text-muted); line-height: 1.5; }

/* ---------------- Top bar ---------------- */

.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 18px 24px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    margin-bottom: 22px;
}

.brand { display: flex; align-items: center; gap: 13px; }

.brand-icon {
    width: 38px; height: 38px;
    border-radius: 11px;
    background: var(--blue);
    display: flex; align-items: center; justify-content: center;
}

.brand-text { font-size: 19px; font-weight: 800; color: var(--text-primary); letter-spacing: -0.01em; }
.brand-sub  { font-size: 13px; color: var(--text-muted); font-weight: 500; margin-top: 2px; }

.pill {
    display: flex; align-items: center; gap: 7px;
    background: var(--green-soft);
    color: var(--green);
    padding: 8px 15px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 700;
    border: 1px solid rgba(34,197,94,0.25);
}
.pill-dot { width: 7px; height: 7px; border-radius: 50%; background: var(--green); box-shadow: 0 0 6px var(--green); }

/* ---------------- Stat cards ---------------- */

.card {
    padding: 20px 22px;
    border-radius: var(--radius-lg);
    background: var(--surface);
    border: 1px solid var(--border);
    margin-bottom: 14px;
}

.icon-circle {
    width: 38px; height: 38px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    margin-bottom: 16px;
}
.icon-circle.blue   { background: var(--blue); }
.icon-circle.purple { background: var(--purple); }
.icon-circle.green  { background: var(--green-strong); }
.icon-circle.red    { background: var(--red-strong); }
.icon-circle.gray   { background: var(--gray); }

.stat-label { font-size: 13px; color: var(--text-secondary); font-weight: 600; }
.stat-value { font-size: 34px; font-weight: 800; margin-top: 6px; color: var(--text-primary); letter-spacing: -0.02em; line-height: 1.1; }
.stat-unit  { font-size: 12.5px; color: var(--text-muted); margin-top: 4px; font-weight: 500; }

/* ---------------- Status cards (Flow Status / Anomaly) ---------------- */

.status-card {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    padding: 16px 18px;
    border-radius: var(--radius-lg);
    background: var(--surface);
    border: 1px solid var(--border);
    margin-bottom: 12px;
}
.status-title { font-size: 12.5px; color: var(--text-secondary); font-weight: 600; margin-bottom: 3px; }
.status-value { font-size: 18px; font-weight: 800; letter-spacing: -0.01em; }
.status-desc  { font-size: 12.5px; color: var(--text-muted); font-weight: 500; margin-top: 3px; }

.status-value.green { color: var(--green); }
.status-value.red   { color: var(--red); }
.status-value.gray  { color: var(--gray); }

/* ---------------- Video ---------------- */

video { border-radius: var(--radius-lg); border: 1px solid var(--border); }

/* ---------------- Buttons ---------------- */

.stButton > button {
    border-radius: var(--radius-md) !important;
    font-weight: 700 !important;
    font-size: 14.5px !important;
    padding: 0.7rem 1rem !important;
    border: none !important;
    background: var(--blue) !important;
    color: #ffffff !important;
    transition: filter 0.15s ease, transform 0.15s ease !important;
}
.stButton > button:hover { filter: brightness(1.1); transform: translateY(-1px); }

/* ---------------- Empty state panels ---------------- */

.panel {
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    background: var(--surface);
    padding: 40px 24px;
    text-align: center;
    color: var(--text-muted);
    font-size: 13.5px;
    font-weight: 500;
}
.panel-icon { font-size: 26px; margin-bottom: 10px; opacity: 0.6; }

/* ---------------- Chart card ---------------- */

.chart-card {
    padding: 18px 20px 6px 20px;
    border-radius: var(--radius-lg);
    background: var(--surface);
    border: 1px solid var(--border);
}

/* ---------------- Flow reference card ---------------- */

.ref-card {
    padding: 14px;
    border-radius: var(--radius-lg);
    background: var(--surface);
    border: 1px solid var(--border);
}
.ref-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 14px;
    border-radius: var(--radius-sm);
    margin-bottom: 8px;
}
.ref-row:last-child { margin-bottom: 0; }
.ref-row.slow   { background: var(--yellow-soft); }
.ref-row.normal { background: var(--green-soft); }
.ref-row.fast   { background: var(--red-soft); }
.ref-row.none   { background: var(--gray-soft); }

.ref-left { display: flex; align-items: center; gap: 10px; }
.ref-dot { width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; }
.ref-dot.slow   { background: var(--yellow); }
.ref-dot.normal { background: var(--green); }
.ref-dot.fast   { background: var(--red); }
.ref-dot.none   { background: var(--gray); }

.ref-label { font-size: 13.5px; font-weight: 700; }
.ref-label.slow   { color: var(--yellow); }
.ref-label.normal { color: var(--green); }
.ref-label.fast   { color: var(--red); }
.ref-label.none   { color: var(--gray); }

.ref-value { font-size: 12.5px; color: var(--text-secondary); font-weight: 600; }

/* ---------------- Footer ---------------- */

.app-footer { text-align: center; color: var(--text-muted); font-size: 12px; font-weight: 500; padding: 20px 0 4px 0; }
.footnote { color: var(--text-muted); font-size: 12px; margin-top: 6px; font-weight: 500; }

hr.divider { border: none; border-top: 1px solid var(--border-soft); margin: 20px 0; }

</style>
""", unsafe_allow_html=True)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown(
        f'''
        <div class="side-brand">
            <div class="side-brand-icon">{icon(ICON_DROPLET, 15)}</div>
            <div class="side-brand-text">IV Drip Monitor</div>
        </div>
        ''',
        unsafe_allow_html=True
    )

    st.markdown('<div class="section-title">Analysis</div>', unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload drip chamber video",
        type=["mp4", "avi", "mov"]
    )

    st.caption("Upload a video containing the IV drip chamber.")

    st.markdown(
        f'''
        <div class="about-card">
            <div class="about-head">
                <div class="about-icon">{icon(ICON_INFO, 13)}</div>
                <div class="about-title">About</div>
            </div>
            <div class="about-body">
                This system uses computer vision to detect drops,
                estimate flow rate, and detect abnormalities.
            </div>
        </div>
        ''',
        unsafe_allow_html=True
    )


# =====================================================
# TOP BAR
# =====================================================

st.markdown(
    f'''
    <div class="topbar">
        <div class="brand">
            <div class="brand-icon">{icon(ICON_DROPLET, 19)}</div>
            <div>
                <div class="brand-text">IV Drip Monitor</div>
                <div class="brand-sub">Computer vision based IV drip flow monitoring system</div>
            </div>
        </div>
        <div class="pill"><span class="pill-dot"></span> System Online</div>
    </div>
    ''',
    unsafe_allow_html=True
)


# =====================================================
# NO VIDEO
# =====================================================

if uploaded_file is None:

    st.markdown(
        '''
        <div class="panel">
            <div class="panel-icon">💧</div>
            Upload a drip chamber video from the sidebar to start the analysis.
        </div>
        ''',
        unsafe_allow_html=True
    )


# =====================================================
# VIDEO UPLOADED
# =====================================================

else:

    video_col, result_col = st.columns([1.4, 1], gap="large")

    # =================================================
    # VIDEO SECTION
    # =================================================

    with video_col:

        st.markdown('<div class="section-title">Input Video</div>', unsafe_allow_html=True)

        st.video(uploaded_file)

        st.write("")

        analyze_button = st.button(
            "▶  Analyze Video",
            type="primary",
            use_container_width=True
        )

        if analyze_button:

            with st.spinner("Analyzing video with YOLO..."):

                try:

                    response = requests.post(
                        "http://127.0.0.1:8000/analyze",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                uploaded_file.type
                            )
                        },
                        timeout=300
                    )

                    if response.status_code == 200:
                        st.session_state["result"] = response.json()
                    else:
                        st.error("FastAPI returned an error.")

                except requests.exceptions.ConnectionError:
                    st.error(
                        "Could not connect to FastAPI. "
                        "Make sure the FastAPI server is running."
                    )

                except requests.exceptions.Timeout:
                    st.error("Video analysis took too long.")

                except Exception as e:
                    st.error("Something went wrong.")
                    st.code(str(e))

    # =================================================
    # RESULTS SECTION
    # =================================================

    with result_col:

        st.markdown('<div class="section-title">Analysis Results</div>', unsafe_allow_html=True)

        if "result" not in st.session_state:

            st.markdown(
                '''
                <div class="panel">
                    <div class="panel-icon">📊</div>
                    Results will appear here after analysis.
                </div>
                ''',
                unsafe_allow_html=True
            )

        else:

            result = st.session_state["result"]

            drop_count = result.get("drop_count", 0)
            drip_rate = result.get("drip_rate", 0)
            flow_status = result.get("flow_status", "Unknown")
            anomaly = result.get("anomaly", False)
            anomaly_status = result.get("anomaly_status", "Unknown")

            # -----------------------------------------
            # STAT CARDS
            # -----------------------------------------

            col1, col2 = st.columns(2)

            with col1:
                st.markdown(
                    f'''
                    <div class="card">
                        <div class="icon-circle blue">{icon(ICON_DROPLET, 17)}</div>
                        <div class="stat-label">Total Drops</div>
                        <div class="stat-value">{drop_count}</div>
                        <div class="stat-unit">drops counted</div>
                    </div>
                    ''',
                    unsafe_allow_html=True
                )

            with col2:
                st.markdown(
                    f'''
                    <div class="card">
                        <div class="icon-circle purple">{icon(ICON_ZAP, 17)}</div>
                        <div class="stat-label">Drip Rate</div>
                        <div class="stat-value">{drip_rate:.2f}</div>
                        <div class="stat-unit">drops / minute</div>
                    </div>
                    ''',
                    unsafe_allow_html=True
                )

            # -----------------------------------------
            # FLOW STATUS
            # -----------------------------------------

            flow_map = {
                "Normal Flow": ("green", "green-strong", "Flow is within the normal range."),
                "Slow Flow":   ("yellow", "gray", "Flow is slower than expected."),
                "Fast Flow":   ("red", "red-strong", "Flow is faster than expected."),
            }
            value_color, circle_color, default_desc = flow_map.get(
                flow_status, ("gray", "gray", "Flow status could not be determined.")
            )
            value_color = "green" if value_color == "green" else ("red" if value_color == "red" else "gray")

            st.markdown(
                f'''
                <div class="status-card">
                    <div class="icon-circle {circle_color}">{icon(ICON_ACTIVITY, 16)}</div>
                    <div>
                        <div class="status-title">Flow Status</div>
                        <div class="status-value {value_color}">{flow_status}</div>
                        <div class="status-desc">{default_desc}</div>
                    </div>
                </div>
                ''',
                unsafe_allow_html=True
            )

            # -----------------------------------------
            # ANOMALY
            # -----------------------------------------

            if anomaly:
                a_circle, a_value_color, a_icon = "red-strong", "red", ICON_ALERT
                a_desc = "Abnormal pattern detected."
            else:
                a_circle, a_value_color, a_icon = "green-strong", "green", ICON_CHECK
                a_desc = "No abnormal pattern detected."

            st.markdown(
                f'''
                <div class="status-card">
                    <div class="icon-circle {a_circle}">{icon(a_icon, 16)}</div>
                    <div>
                        <div class="status-title">Anomaly Check</div>
                        <div class="status-value {a_value_color}">{anomaly_status}</div>
                        <div class="status-desc">{a_desc}</div>
                    </div>
                </div>
                ''',
                unsafe_allow_html=True
            )

            st.markdown(
                f'<div class="footnote">Source file: '
                f'{result.get("filename", uploaded_file.name)}</div>',
                unsafe_allow_html=True
            )


# =====================================================
# CHART + FLOW REFERENCE
# =====================================================

def render_drip_chart(df):
    """Matplotlib chart styled to match the reference: blue line with
    markers, dashed color-coded threshold lines with inline labels."""

    fig, ax = plt.subplots(figsize=(9.2, 3.5), dpi=160)
    fig.patch.set_facecolor("#12151c")
    ax.set_facecolor("#12151c")

    x = df.index
    y = df["Drip Rate"]

    ax.plot(
        x, y,
        color="#3d63f5", linewidth=2.3,
        marker="o", markersize=5.5,
        markerfacecolor="#3d63f5", markeredgecolor="#12151c",
        markeredgewidth=1.3, zorder=3
    )

    ax.axhline(20, color="#eab308", linestyle=(0, (5, 4)), linewidth=1.3, zorder=1)
    ax.axhline(100, color="#ef4444", linestyle=(0, (5, 4)), linewidth=1.3, zorder=1)

    xmax = x.max()
    ax.text(xmax, 100, "Fast Flow (> 100)", color="#ef4444", fontsize=8.5,
            va="bottom", ha="right", fontweight="bold")
    ax.text(xmax, 60, "Normal Flow (20 - 100)", color="#22c55e", fontsize=8.5,
            va="center", ha="right", fontweight="bold")
    ax.text(xmax, 20, "Slow Flow (< 20)", color="#eab308", fontsize=8.5,
            va="top", ha="right", fontweight="bold")

    ax.set_xlabel("Time (seconds)", color="#a4abb8", fontsize=9.5, fontweight="medium", labelpad=8)
    ax.set_ylabel("Drip Rate (drops/min)", color="#a4abb8", fontsize=9.5, labelpad=8)

    ax.tick_params(colors="#5f6673", labelsize=8.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#262b36")
    ax.spines["bottom"].set_color("#262b36")

    ax.grid(True, color="#1c2029", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.set_ylim(0, max(120, float(y.max()) * 1.25))

    fig.tight_layout()
    return fig


if "result" in st.session_state:

    result = st.session_state["result"]
    rate_history = result.get("rate_history", [])

    if len(rate_history) > 1:

        st.markdown('<hr class="divider">', unsafe_allow_html=True)

        chart_col, ref_col = st.columns([2.1, 1], gap="large")

        with chart_col:
            st.markdown('<div class="section-title">Drip Rate Over Time</div>', unsafe_allow_html=True)

            df = pd.DataFrame(rate_history)
            df = df.rename(columns={"time": "Time", "rate": "Drip Rate"})
            df = df.set_index("Time")

            st.markdown('<div class="chart-card">', unsafe_allow_html=True)
            fig = render_drip_chart(df)
            st.pyplot(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with ref_col:
            st.markdown('<div class="section-title">Flow Reference</div>', unsafe_allow_html=True)

            st.markdown(
                '''
                <div class="ref-card">
                    <div class="ref-row slow">
                        <div class="ref-left"><span class="ref-dot slow"></span>
                            <span class="ref-label slow">Slow Flow</span></div>
                        <span class="ref-value">&lt; 20 drops/min</span>
                    </div>
                    <div class="ref-row normal">
                        <div class="ref-left"><span class="ref-dot normal"></span>
                            <span class="ref-label normal">Normal Flow</span></div>
                        <span class="ref-value">20 - 100 drops/min</span>
                    </div>
                    <div class="ref-row fast">
                        <div class="ref-left"><span class="ref-dot fast"></span>
                            <span class="ref-label fast">Fast Flow</span></div>
                        <span class="ref-value">&gt; 100 drops/min</span>
                    </div>
                    <div class="ref-row none">
                        <div class="ref-left"><span class="ref-dot none"></span>
                            <span class="ref-label none">No Flow</span></div>
                        <span class="ref-value">No drop for &ge; 3 sec</span>
                    </div>
                </div>
                ''',
                unsafe_allow_html=True
            )

        st.markdown(
            '<div class="footnote" style="text-align:center;">'
            "Flow categories are based on the project's configured thresholds."
            '</div>',
            unsafe_allow_html=True
        )

    else:

        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        st.markdown(
            '''
            <div class="panel">
                <div class="panel-icon">📈</div>
                Not enough drop data to generate the graph.
            </div>
            ''',
            unsafe_allow_html=True
        )


# =====================================================
# FOOTER
# =====================================================

st.markdown('<hr class="divider">', unsafe_allow_html=True)
st.markdown(
    '<div class="app-footer">IV Drip Monitor · Computer Vision Prototype</div>',
    unsafe_allow_html=True
)