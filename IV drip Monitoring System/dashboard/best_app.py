import streamlit as st
import requests
import pandas as pd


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
# STYLES — clean, professional, modern dashboard
# =====================================================

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">

<style>

:root {
    --bg:            #0d0f13;
    --surface:       #14171d;
    --surface-2:     #1a1e26;
    --border:        rgba(255,255,255,0.08);
    --border-soft:   rgba(255,255,255,0.05);
    --text-primary:  #f2f3f5;
    --text-secondary:#9aa2b1;
    --text-muted:    #5b6272;
    --accent:        #4f7cff;
    --accent-soft:   rgba(79,124,255,0.12);
    --success:       #22c55e;
    --success-soft:  rgba(34,197,94,0.10);
    --warning:       #eab308;
    --warning-soft:  rgba(234,179,8,0.10);
    --danger:        #ef4444;
    --danger-soft:   rgba(239,68,68,0.10);
    --neutral:       #6b7280;
    --neutral-soft:  rgba(107,114,128,0.12);
    --radius-lg:     16px;
    --radius-md:     12px;
    --radius-sm:     8px;
}

html, body, [class*="css"] { font-family: 'Inter', -apple-system, sans-serif; }

/* remove default streamlit chrome, but keep the sidebar
   collapse/expand control usable and visible */
header[data-testid="stHeader"] {
    background: transparent;
}
header[data-testid="stHeader"] div[data-testid="stToolbar"] { display: none; }
header[data-testid="stHeader"] div[data-testid="stDecoration"] { display: none; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

/* sidebar always visible — do not rely on Streamlit's
   collapse/expand state or the toggle control at all */
section[data-testid="stSidebar"] {
    display: block !important;
    visibility: visible !important;
    transform: none !important;
    min-width: 280px !important;
    width: 280px !important;
    margin-left: 0px !important;
}
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarCollapseButton"] {
    display: none !important;
}

.stApp { background: var(--bg); color: var(--text-primary); }

.block-container {
    padding-top: 1.75rem;
    padding-bottom: 2rem;
    max-width: 1280px;
}

hr, div[data-testid="stDivider"] { border-color: var(--border-soft) !important; }

/* ---------------- Top bar ---------------- */

.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 18px 24px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    margin-bottom: 24px;
}

.brand {
    display: flex;
    align-items: center;
    gap: 12px;
}

.brand-icon {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    background: var(--accent-soft);
    border: 1px solid rgba(79,124,255,0.25);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
}

.brand-text {
    font-size: 17px;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.01em;
}

.brand-sub {
    font-size: 12.5px;
    color: var(--text-muted);
    font-weight: 500;
    margin-top: 1px;
}

.pill {
    display: flex;
    align-items: center;
    gap: 6px;
    background: var(--surface-2);
    color: var(--text-secondary);
    padding: 7px 14px;
    border-radius: 999px;
    font-size: 12.5px;
    font-weight: 600;
    border: 1px solid var(--border);
}

.pill-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--success);
    box-shadow: 0 0 6px var(--success);
}

/* ---------------- Sidebar ---------------- */

section[data-testid="stSidebar"] {
    background-color: var(--surface);
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] .block-container { padding-top: 1.6rem; }

section[data-testid="stSidebar"] h2 {
    color: var(--text-primary) !important;
    font-weight: 700 !important;
    font-size: 15.5px !important;
    letter-spacing: -0.01em;
}

section[data-testid="stSidebar"] label {
    color: var(--text-secondary) !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}

section[data-testid="stSidebar"] .stFileUploader section {
    background: var(--surface-2);
    border: 1px dashed var(--border);
    border-radius: var(--radius-md);
}

section[data-testid="stSidebar"] .stCaption, section[data-testid="stSidebar"] small {
    color: var(--text-muted) !important;
}

/* ---------------- Section labels ---------------- */

.section-title {
    font-size: 12px;
    font-weight: 700;
    color: var(--text-muted);
    margin: 2px 0 12px 2px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

/* ---------------- Stat cards ---------------- */

.card {
    padding: 20px 22px;
    border-radius: var(--radius-lg);
    background: var(--surface);
    border: 1px solid var(--border);
    margin-bottom: 14px;
}

.card-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 14px;
}

.icon-badge {
    width: 34px;
    height: 34px;
    border-radius: var(--radius-sm);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 15px;
}

.icon-drop { background: var(--accent-soft); }
.icon-rate { background: rgba(168,85,247,0.12); }

.label {
    font-size: 12px;
    letter-spacing: 0.02em;
    color: var(--text-muted);
    font-weight: 600;
}

.value {
    font-size: 32px;
    font-weight: 800;
    margin-top: 6px;
    color: var(--text-primary);
    letter-spacing: -0.02em;
    line-height: 1.1;
}

.unit {
    font-size: 12.5px;
    color: var(--text-muted);
    margin-top: 3px;
    font-weight: 500;
}

/* ---------------- Status rows ---------------- */

.status {
    padding: 14px 16px;
    border-radius: var(--radius-md);
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13.5px;
    font-weight: 600;
    margin-bottom: 10px;
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text-primary);
}

.status-icon {
    width: 26px;
    height: 26px;
    border-radius: 7px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    flex-shrink: 0;
}

.status-text-sub {
    font-size: 11.5px;
    color: var(--text-muted);
    font-weight: 500;
    margin-top: 1px;
}

.status.good .status-icon  { background: var(--success-soft); color: var(--success); }
.status.warn .status-icon  { background: var(--warning-soft); color: var(--warning); }
.status.bad  .status-icon  { background: var(--danger-soft);  color: var(--danger); }
.status.none .status-icon  { background: var(--neutral-soft); color: var(--neutral); }

/* ---------------- Video ---------------- */

video {
    border-radius: var(--radius-lg);
    border: 1px solid var(--border);
}

/* ---------------- Buttons ---------------- */

.stButton > button {
    border-radius: var(--radius-md) !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 0.65rem 1rem !important;
    border: none !important;
    background: var(--accent) !important;
    color: #ffffff !important;
    transition: filter 0.15s ease, transform 0.15s ease !important;
}

.stButton > button:hover {
    filter: brightness(1.08);
    transform: translateY(-1px);
}

/* ---------------- Panels / empty states ---------------- */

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

.panel-icon {
    font-size: 26px;
    margin-bottom: 10px;
    opacity: 0.6;
}

/* ---------------- Chart card ---------------- */

.chart-card {
    padding: 22px 22px 8px 22px;
    border-radius: var(--radius-lg);
    background: var(--surface);
    border: 1px solid var(--border);
}

/* ---------------- Reference legend ---------------- */

.ref-card {
    padding: 16px 18px;
    border-radius: var(--radius-md);
    background: var(--surface);
    border: 1px solid var(--border);
    height: 100%;
}

.ref-swatch {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 12.5px;
    font-weight: 700;
    color: var(--text-primary);
}

.ref-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
}

.ref-dot.slow { background: var(--warning); }
.ref-dot.normal { background: var(--success); }
.ref-dot.fast { background: var(--danger); }
.ref-dot.none { background: var(--neutral); }

.ref-value {
    font-size: 13.5px;
    color: var(--text-secondary);
    font-weight: 600;
    margin-top: 8px;
}

/* Streamlit metric override, unused now but keep tidy if referenced elsewhere */
div[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 12px 14px;
}
div[data-testid="stMetricLabel"] { color: var(--text-muted) !important; }
div[data-testid="stMetricValue"] { color: var(--text-primary) !important; font-size: 18px !important; }

/* ---------------- Footer ---------------- */

.app-footer {
    text-align: center;
    color: var(--text-muted);
    font-size: 12px;
    font-weight: 500;
    padding: 18px 0 4px 0;
}

.footnote {
    color: var(--text-muted);
    font-size: 11.5px;
    margin-top: 4px;
    font-weight: 500;
}

hr.divider {
    border: none;
    border-top: 1px solid var(--border-soft);
    margin: 20px 0;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# HEADER
# =====================================================

st.markdown(
    '''
    <div class="topbar">
        <div class="brand">
            <div class="brand-icon">💧</div>
            <div>
                <div class="brand-text">IV Drip Monitor</div>
                <div class="brand-sub">Computer vision based IV drip flow monitoring system</div>
            </div>
        </div>
        <div class="pill"><span class="pill-dot"></span> System online</div>
    </div>
    ''',
    unsafe_allow_html=True
)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.header("Analysis")

    uploaded_file = st.file_uploader(
        "Upload drip chamber video",
        type=["mp4", "avi", "mov"]
    )

    st.caption("Upload a video containing the IV drip chamber.")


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
            "Analyze Video",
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
                        <div class="card-row">
                            <div class="icon-badge icon-drop">💧</div>
                        </div>
                        <div class="label">Total Drops</div>
                        <div class="value">{drop_count}</div>
                        <div class="unit">drops counted</div>
                    </div>
                    ''',
                    unsafe_allow_html=True
                )

            with col2:
                st.markdown(
                    f'''
                    <div class="card">
                        <div class="card-row">
                            <div class="icon-badge icon-rate">⚡</div>
                        </div>
                        <div class="label">Drip Rate</div>
                        <div class="value">{drip_rate:.2f}</div>
                        <div class="unit">drops / minute</div>
                    </div>
                    ''',
                    unsafe_allow_html=True
                )

            st.markdown('<hr class="divider">', unsafe_allow_html=True)

            # -----------------------------------------
            # FLOW STATUS
            # -----------------------------------------

            flow_map = {
                "Normal Flow": ("good", "🟢"),
                "Slow Flow":   ("warn", "🟡"),
                "Fast Flow":   ("bad",  "🔴"),
            }
            flow_class, flow_icon = flow_map.get(flow_status, ("none", "⚫"))

            st.markdown(
                f'''
                <div class="status {flow_class}">
                    <div class="status-icon">{flow_icon}</div>
                    <div>
                        <div>Flow Status</div>
                        <div class="status-text-sub">{flow_status}</div>
                    </div>
                </div>
                ''',
                unsafe_allow_html=True
            )

            # -----------------------------------------
            # ANOMALY
            # -----------------------------------------

            anomaly_class = "bad" if anomaly else "good"
            anomaly_icon = "⚠️" if anomaly else "✓"

            st.markdown(
                f'''
                <div class="status {anomaly_class}">
                    <div class="status-icon">{anomaly_icon}</div>
                    <div>
                        <div>Anomaly Check</div>
                        <div class="status-text-sub">{anomaly_status}</div>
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
# GRAPH
# =====================================================

if "result" in st.session_state:

    result = st.session_state["result"]
    rate_history = result.get("rate_history", [])

    if len(rate_history) > 1:

        st.markdown('<hr class="divider">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Drip Rate Over Time</div>', unsafe_allow_html=True)

        df = pd.DataFrame(rate_history)
        df = df.rename(columns={"time": "Time", "rate": "Drip Rate"})
        df = df.set_index("Time")

        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.line_chart(df, y="Drip Rate", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.write("")
        st.markdown('<div class="section-title">Flow Reference</div>', unsafe_allow_html=True)

        ref1, ref2, ref3, ref4 = st.columns(4)

        with ref1:
            st.markdown(
                '''
                <div class="ref-card">
                    <div class="ref-swatch"><span class="ref-dot slow"></span> Slow Flow</div>
                    <div class="ref-value">&lt; 20 drops/min</div>
                </div>
                ''',
                unsafe_allow_html=True
            )

        with ref2:
            st.markdown(
                '''
                <div class="ref-card">
                    <div class="ref-swatch"><span class="ref-dot normal"></span> Normal Flow</div>
                    <div class="ref-value">20–100 drops/min</div>
                </div>
                ''',
                unsafe_allow_html=True
            )

        with ref3:
            st.markdown(
                '''
                <div class="ref-card">
                    <div class="ref-swatch"><span class="ref-dot fast"></span> Fast Flow</div>
                    <div class="ref-value">&gt; 100 drops/min</div>
                </div>
                ''',
                unsafe_allow_html=True
            )

        with ref4:
            st.markdown(
                '''
                <div class="ref-card">
                    <div class="ref-swatch"><span class="ref-dot none"></span> No Flow</div>
                    <div class="ref-value">&ge; 3 sec</div>
                </div>
                ''',
                unsafe_allow_html=True
            )

        st.markdown(
            '<div class="footnote" style="margin-top:12px;">'
            'Flow categories are based on the project\'s configured thresholds.'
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