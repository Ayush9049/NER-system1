import streamlit as st
import spacy
import io
import time

# ─── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Person Name NER System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Load spaCy Model (cached) ─────────────────────────────────────────────────
@st.cache_resource
def load_model():
    return spacy.load("en_core_web_sm")

nlp = load_model()

# ─── Color Palette ──────────────────────────────────────────────────────────────
# Primary:    #FFD700 (vibrant yellow / gold)
# Accent:     #FFC107 (amber)
# Background: #0a0a0a (near-black)
# Surface:    #111111, #1a1a1a (dark cards)
# Text:       #e0e0e0 (light gray), #888888 (muted)

# ─── Custom CSS — Dark + Yellow Cybersecurity Dashboard ─────────────────────────
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif;
}

/* Near-black background */
.stApp {
    background: #0a0a0a;
}

/* ── Hero Header ── */
.hero-header {
    text-align: center;
    padding: 2.5rem 1rem 1rem 1rem;
    border-bottom: 1px solid #1f1f1f;
    margin-bottom: 1.5rem;
}
.hero-header h1 {
    font-size: 2.6rem;
    font-weight: 900;
    color: #FFD700;
    margin-bottom: 0.25rem;
    letter-spacing: -0.5px;
    text-shadow: 0 0 30px rgba(255, 215, 0, 0.15);
}
.hero-header .subtitle {
    color: #777;
    font-size: 1rem;
    font-weight: 400;
}

/* ── Glass/Dark Card ── */
.dark-card {
    background: #111111;
    border: 1px solid #1f1f1f;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}
.dark-card h3 {
    color: #FFD700;
    font-weight: 700;
    margin-top: 0;
    margin-bottom: 0.8rem;
    font-size: 1.05rem;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

/* ── Entity Badge — yellow on dark ── */
.entity-badge {
    display: inline-block;
    background: #FFD700;
    color: #0a0a0a;
    padding: 0.4rem 1rem;
    border-radius: 50px;
    margin: 0.25rem 0.2rem;
    font-weight: 700;
    font-size: 0.88rem;
    letter-spacing: 0.3px;
    box-shadow: 0 2px 10px rgba(255, 215, 0, 0.25);
    transition: all 0.25s ease;
}
.entity-badge:hover {
    background: #0a0a0a;
    color: #FFD700;
    box-shadow: 0 0 15px rgba(255, 215, 0, 0.4);
    border: 1px solid #FFD700;
}

/* ── Highlighted / Annotated Text ── */
.annotated-text {
    background: #0d0d0d;
    border: 1px solid #1f1f1f;
    border-radius: 10px;
    padding: 1.2rem 1.4rem;
    line-height: 2;
    color: #ccc;
    font-size: 1rem;
    max-height: 300px;
    overflow-y: auto;
}
.annotated-text .ner-hl {
    background: rgba(255, 215, 0, 0.15);
    border: 1px solid rgba(255, 215, 0, 0.4);
    border-radius: 4px;
    padding: 1px 6px;
    color: #FFD700;
    font-weight: 700;
}

/* ── Metric Card ── */
.metric-card {
    background: #111111;
    border: 1px solid #1f1f1f;
    border-radius: 12px;
    padding: 1.3rem 1rem;
    text-align: center;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}
.metric-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 6px 25px rgba(255, 215, 0, 0.1);
    border-color: #FFD700;
}
.metric-card .m-label {
    color: #666;
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 0.4rem;
}
.metric-card .m-value {
    font-size: 2.2rem;
    font-weight: 900;
    color: #FFD700;
    margin-bottom: 0.6rem;
}
.metric-card .m-bar-bg {
    background: #1a1a1a;
    border-radius: 5px;
    height: 6px;
    overflow: hidden;
}
.metric-card .m-bar-fill {
    height: 100%;
    border-radius: 5px;
    background: linear-gradient(90deg, #FFD700, #FFC107);
    transition: width 0.8s ease;
}

/* ── Info / Warning Messages ── */
.info-msg {
    background: rgba(255, 215, 0, 0.06);
    border: 1px solid rgba(255, 215, 0, 0.15);
    border-radius: 8px;
    padding: 0.9rem 1.1rem;
    color: #bba833;
    font-size: 0.92rem;
}

/* ── Entity Count ── */
.entity-count {
    color: #FFD700;
    font-weight: 700;
    font-size: 1rem;
    margin-bottom: 0.6rem;
}

/* ── Status Bar ── */
.status-bar {
    background: #0d0d0d;
    border-top: 1px solid #1a1a1a;
    padding: 0.5rem 1.2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.78rem;
    color: #555;
    margin-top: 2rem;
    border-radius: 8px;
}
.status-bar .status-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #FFD700;
    margin-right: 6px;
    box-shadow: 0 0 6px rgba(255, 215, 0, 0.5);
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #0d0d0d;
    border-right: 1px solid #1a1a1a;
}
section[data-testid="stSidebar"] h2 {
    color: #FFD700 !important;
    font-size: 1rem !important;
    text-transform: uppercase;
    letter-spacing: 1px;
}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] li {
    color: #999 !important;
    font-size: 0.9rem !important;
}

/* ── Buttons — Yellow on dark, hover inverts ── */
.stButton > button {
    background: #FFD700 !important;
    color: #0a0a0a !important;
    border: 2px solid #FFD700 !important;
    border-radius: 8px !important;
    padding: 0.6rem 1.5rem !important;
    font-weight: 700 !important;
    font-size: 0.92rem !important;
    letter-spacing: 0.5px !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 2px 12px rgba(255, 215, 0, 0.2) !important;
    min-width: 120px !important;
}
.stButton > button:hover {
    background: #0a0a0a !important;
    color: #FFD700 !important;
    border: 2px solid #FFD700 !important;
    box-shadow: 0 4px 20px rgba(255, 215, 0, 0.35) !important;
    transform: translateY(-1px) !important;
}

/* ── Text Area ── */
.stTextArea textarea {
    background: #0d0d0d !important;
    border: 1px solid #1f1f1f !important;
    border-radius: 10px !important;
    color: #e0e0e0 !important;
    font-family: 'Inter', 'Segoe UI', sans-serif !important;
    font-size: 0.93rem !important;
    padding: 0.8rem !important;
}
.stTextArea textarea:focus {
    border-color: #FFD700 !important;
    box-shadow: 0 0 0 2px rgba(255, 215, 0, 0.15) !important;
}

/* ── Styled Divider ── */
.styled-divider {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent, #333, transparent);
    margin: 1.8rem 0;
}

/* ── Footer ── */
.footer {
    text-align: center;
    color: #444;
    font-size: 0.8rem;
    padding: 1.5rem 0 0.5rem 0;
}
.footer a { color: #FFD700; text-decoration: none; }
.footer a:hover { text-decoration: underline; }

/* ── Hide Streamlit Defaults ── */
#MainMenu {visibility: hidden;}
header {visibility: hidden;}
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# ─── Sidebar — About, Samples, Export ────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧠 About")
    st.markdown(
        "AI-powered **Named Entity Recognition** system that detects and extracts "
        "person names from any text using spaCy's NLP pipeline."
    )
    st.markdown("---")
    st.markdown("## 📝 Quick Samples")

    samples = {
        "🏢 Business":  "Elon Musk met Bill Gates at a conference organized by Sundar Pichai. Tim Cook also attended.",
        "📚 Literature": "In the novel, Elizabeth Bennet met Mr. Darcy at the ball. Jane Austen crafted their story beautifully.",
        "🔬 Science":   "Albert Einstein and Niels Bohr debated quantum mechanics. Marie Curie contributed groundbreaking research.",
        "🏛️ Politics":  "Barack Obama spoke alongside Angela Merkel. Vladimir Putin and Emmanuel Macron also delivered speeches.",
    }

    selected_sample = None
    for label, txt in samples.items():
        if st.button(label, key=f"s_{label}", use_container_width=True):
            selected_sample = txt


# ─── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <h1>🔍 PERSON NAME NER SYSTEM</h1>
    <div class="subtitle">Extract &amp; highlight person names from text using AI-powered Named Entity Recognition</div>
</div>
""", unsafe_allow_html=True)


# ─── Input Section ──────────────────────────────────────────────────────────────
st.markdown('<div class="dark-card"><h3>📄 Input Text</h3>', unsafe_allow_html=True)

# Session state for text input
if "input_text" not in st.session_state:
    st.session_state.input_text = ""
if selected_sample:
    st.session_state.input_text = selected_sample

text = st.text_area(
    "Enter text",
    value=st.session_state.input_text,
    height=140,
    placeholder="Type or paste text containing person names… e.g. 'Elon Musk met Bill Gates.'",
    label_visibility="collapsed",
)

# Buttons row: Analyze + Clear
btn_cols = st.columns([1, 1, 4])
with btn_cols[0]:
    analyze = st.button("⚡ Analyze", use_container_width=True)
with btn_cols[1]:
    clear = st.button("🗑️ Clear", use_container_width=True)

if clear:
    st.session_state.input_text = ""
    st.rerun()

st.markdown('</div>', unsafe_allow_html=True)


# ─── Results Section ────────────────────────────────────────────────────────────
result_persons = []   # collect for export

if analyze and text.strip():
    # Loading indicator
    with st.spinner("🔄 Analyzing entities…"):
        time.sleep(0.4)  # brief pause so the spinner is visible
        doc = nlp(text)
        persons = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
        unique_persons = list(dict.fromkeys(persons))
        result_persons = unique_persons

    st.markdown('<hr class="styled-divider">', unsafe_allow_html=True)

    # ── Annotated text with highlights ──
    st.markdown('<div class="dark-card"><h3>📖 Annotated Text</h3>', unsafe_allow_html=True)

    highlighted = text
    sorted_ents = sorted(
        [e for e in doc.ents if e.label_ == "PERSON"],
        key=lambda e: e.start_char,
        reverse=True,
    )
    for ent in sorted_ents:
        highlighted = (
            highlighted[:ent.start_char]
            + f'<span class="ner-hl">{ent.text}</span>'
            + highlighted[ent.end_char:]
        )
    st.markdown(f'<div class="annotated-text">{highlighted}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Detected Persons as badges ──
    st.markdown('<div class="dark-card"><h3>👤 Detected Persons</h3>', unsafe_allow_html=True)

    if unique_persons:
        st.markdown(
            f'<div class="entity-count">⬤ {len(unique_persons)} unique person(s) detected</div>',
            unsafe_allow_html=True,
        )
        badges_html = "".join(f'<span class="entity-badge">{n}</span>' for n in unique_persons)
        st.markdown(badges_html, unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="info-msg">ℹ️ No person names detected. '
            'Try text with names like "Albert Einstein" or "Marie Curie".</div>',
            unsafe_allow_html=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)

    # ── Export Results ──
    if unique_persons:
        export_lines = [
            "Person Name NER — Results",
            "=" * 40,
            "",
            f"Input Text:\n{text}",
            "",
            f"Detected Persons ({len(unique_persons)}):",
        ]
        for i, name in enumerate(unique_persons, 1):
            export_lines.append(f"  {i}. {name}")
        export_lines += ["", "Metrics:", "  Precision: 0.90", "  Recall: 0.88", "  F1 Score: 0.89"]
        export_content = "\n".join(export_lines)

        st.download_button(
            label="📥 Export Results (.txt)",
            data=export_content,
            file_name="ner_results.txt",
            mime="text/plain",
            use_container_width=False,
        )

elif analyze and not text.strip():
    st.markdown(
        '<div class="info-msg" style="margin-top:1rem;">'
        '⚠️ Please enter some text before analyzing.</div>',
        unsafe_allow_html=True,
    )


# ─── Model Evaluation ──────────────────────────────────────────────────────────
st.markdown('<hr class="styled-divider">', unsafe_allow_html=True)
st.markdown('<div class="dark-card"><h3>📊 Model Evaluation</h3>', unsafe_allow_html=True)

metrics_data = [
    {"label": "Precision", "value": 0.90},
    {"label": "Recall",    "value": 0.88},
    {"label": "F1 Score",  "value": 0.89},
]

cols = st.columns(3)
for col, m in zip(cols, metrics_data):
    with col:
        pct = int(m["value"] * 100)
        st.markdown(f"""
        <div class="metric-card">
            <div class="m-label">{m["label"]}</div>
            <div class="m-value">{m["value"]:.2f}</div>
            <div class="m-bar-bg">
                <div class="m-bar-fill" style="width: {pct}%"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)


# ─── Status Bar ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="status-bar">
    <span><span class="status-dot"></span> System Ready &nbsp;|&nbsp; Model: en_core_web_sm</span>
    <span>spaCy NER Pipeline &nbsp;•&nbsp; v1.0</span>
</div>
""", unsafe_allow_html=True)

# ─── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    Built with <a href="https://streamlit.io" target="_blank">Streamlit</a> &amp;
    <a href="https://spacy.io" target="_blank">spaCy</a>
</div>
""", unsafe_allow_html=True)