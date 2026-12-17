
from pathlib import Path
import sys
from urllib.parse import urlparse

import joblib
import pandas as pd
import streamlit as st


# ============================================================
# PHISHLENS - PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = BASE_DIR / "src"
MODEL_PATH = BASE_DIR / "models" / "url_only_model.joblib"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

st.set_page_config(
    page_title="PhishLens | URL Security",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# IMPORT EXISTING URL FEATURE EXTRACTOR
# ============================================================

try:
    from url_analyzer import extract_url_features
    FEATURE_IMPORT_ERROR = None
except Exception as exc:
    extract_url_features = None
    FEATURE_IMPORT_ERROR = str(exc)


# ============================================================
# LOAD EXISTING TRAINED MODEL
# ============================================================

@st.cache_resource
def load_model(path):
    return joblib.load(path)


model = None
MODEL_ERROR = None

if MODEL_PATH.exists():
    try:
        model = load_model(str(MODEL_PATH))
    except Exception as exc:
        MODEL_ERROR = str(exc)
else:
    MODEL_ERROR = (
        f"Model file not found: {MODEL_PATH}"
    )


# ============================================================
# SESSION STATE
# ============================================================

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "scan_history" not in st.session_state:
    st.session_state.scan_history = []

if "latest_result" not in st.session_state:
    st.session_state.latest_result = None


# ============================================================
# PROFESSIONAL PHISHLENS DESIGN
# ============================================================

st.markdown("""
<style>
@import url(
'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap'
);

:root {
    --navy: #10233F;
    --navy-deep: #0B1930;
    --blue: #1769D2;
    --blue-hover: #0E56B7;
    --text: #1D2C40;
    --muted: #66768A;
    --line: #DCE5EF;
    --page: #F4F7FB;
    --green: #16835D;
    --red: #C73A50;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: var(--page);
    color: var(--text);
}

#MainMenu, footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1220px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

.brand {
    font-family: 'Manrope', sans-serif;
    font-size: 27px;
    font-weight: 800;
    letter-spacing: -0.8px;
    color: var(--navy);
}

.brand .accent {
    color: var(--blue);
}

.brand-sub {
    color: var(--muted);
    font-size: 10px;
    letter-spacing: 2px;
    margin-top: 2px;
}

.hero {
    background: linear-gradient(115deg, #10233F, #173B65);
    border-radius: 18px;
    padding: 36px;
    margin: 25px 0;
    color: #FFFFFF;
    box-shadow: 0 12px 30px rgba(16, 35, 63, 0.12);
    box-sizing: border-box;
    width: 100%;
    max-width: 100%;
}

.hero .eyebrow {
    color: #A9DDFB;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero-title {
    color: #FFFFFF;
    font-family: 'Manrope', sans-serif;
    font-size: clamp(32px, 4.4vw, 49px);
    font-weight: 800;
    line-height: 1.12;
    letter-spacing: -1.5px;
    margin: 15px 0;
}

.hero-title .accent {
    color: #7BD7FF;
}

.hero-copy {
    color: #D5E2F0;
    font-size: 14px;
    line-height: 1.8;
    max-width: 760px;
}

.section-title {
    font-family: 'Manrope', sans-serif;
    color: var(--navy);
    font-size: 23px;
    font-weight: 800;
    margin: 8px 0;
}

.section-copy {
    color: var(--muted);
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 16px;
}

.eyebrow {
    color: var(--blue);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.8px;
    text-transform: uppercase;
}

.stTextInput label {
    color: var(--text) !important;
    font-weight: 600 !important;
}

.stTextInput input {
    background: #FFFFFF !important;
    color: #203650 !important;
    border: 1px solid #C8D6E6 !important;
    border-radius: 9px !important;
    min-height: 48px;
    caret-color: #1769D2 !important;
}

.stTextInput input::placeholder {
    color: #8190A3 !important;
    opacity: 1 !important;
}

.stTextInput input:focus {
    border-color: var(--blue) !important;
    box-shadow: 0 0 0 1px var(--blue) !important;
}

.stFormSubmitButton button {
    background: var(--blue) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--blue) !important;
    border-radius: 9px !important;
    min-height: 46px;
    font-weight: 700 !important;
}

.stFormSubmitButton button:hover {
    background: var(--blue-hover) !important;
    border-color: var(--blue-hover) !important;
}

.stButton button {
    background: #FFFFFF;
    color: var(--navy);
    border: 1px solid #CBD7E5;
    border-radius: 8px;
    font-weight: 600;
}

.stButton button:hover {
    color: var(--blue);
    border-color: var(--blue);
}

.result {
    padding: 22px;
    border-radius: 12px;
    margin: 18px 0;
}

.result.bad {
    background: #FFF2F3;
    border: 1px solid #F1C4CB;
}

.result.good {
    background: #EDF9F3;
    border: 1px solid #B9E4CF;
}

.result-title {
    font-family: 'Manrope', sans-serif;
    font-size: 22px;
    font-weight: 800;
    margin-bottom: 7px;
}

.result-copy {
    color: #43546A;
    font-size: 13px;
    line-height: 1.7;
}

.data-box {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 18px;
    min-height: 88px;
    overflow-wrap: anywhere;
}

.data-value {
    font-family: 'Manrope', sans-serif;
    font-size: 22px;
    font-weight: 800;
    color: var(--navy);
}

.data-label {
    color: var(--muted);
    font-size: 10px;
    letter-spacing: 1px;
    margin-top: 7px;
    text-transform: uppercase;
}

.stat-card {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 19px;
    min-height: 105px;
}

.stat-value {
    color: var(--navy);
    font-family: 'Manrope', sans-serif;
    font-size: 28px;
    font-weight: 800;
}

.stat-label {
    color: var(--muted);
    font-size: 11px;
    margin-top: 5px;
}

.info-box {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 19px;
    min-height: 130px;
}

.info-no {
    color: var(--blue);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.5px;
}

.info-heading {
    font-family: 'Manrope', sans-serif;
    color: var(--navy);
    font-size: 15px;
    font-weight: 800;
    margin: 11px 0 6px;
}

.info-copy {
    color: var(--muted);
    font-size: 12px;
    line-height: 1.7;
}

.footer {
    background: var(--navy-deep);
    border-radius: 13px;
    margin-top: 42px;
    padding: 24px;
    color: #D0DCEC;
    text-align: center;
    font-size: 11px;
    line-height: 1.9;
}

.footer .brand {
    color: #FFFFFF;
    font-size: 22px;
}

.footer .brand .accent {
    color: #7BD7FF;
}

hr {
    border-color: var(--line) !important;
}

@media (max-width: 700px) {
    .hero {
        padding: 23px;
    }

    .hero-title {
        font-size: 32px;
    }

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# URL VALIDATION
# ============================================================

def normalise_url(raw_url):
    value = raw_url.strip()

    if not value:
        raise ValueError("Please enter a website URL.")

    if any(char.isspace() for char in value):
        raise ValueError("The URL must not contain spaces.")

    if not value.lower().startswith(("http://", "https://")):
        value = "https://" + value

    parsed = urlparse(value)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname or "." not in parsed.hostname:
        raise ValueError("Please enter a valid domain name.")

    if parsed.username or parsed.password:
        raise ValueError(
            "URLs containing embedded login credentials are not accepted."
        )

    try:
        parsed.port
    except ValueError:
        raise ValueError("The URL contains an invalid port number.")

    return value


# ============================================================
# FEATURE EXTRACTION
# ============================================================

def prepare_features(url):
    if extract_url_features is None:
        raise RuntimeError(
            "Could not import extract_url_features from "
            "src/url_analyzer.py. " + str(FEATURE_IMPORT_ERROR)
        )

    extracted = extract_url_features(url)

    if isinstance(extracted, pd.DataFrame):
        features = extracted.copy()

    elif isinstance(extracted, pd.Series):
        features = extracted.to_frame().T

    elif isinstance(extracted, dict):
        features = pd.DataFrame([extracted])

    else:
        features = pd.DataFrame(extracted)

    expected = list(
        getattr(model, "feature_names_in_", [])
    )

    if expected:
        missing = [
            name for name in expected
            if name not in features.columns
        ]

        if missing:
            raise ValueError(
                "The URL feature extractor is missing model features: "
                + ", ".join(missing)
            )

        features = features.reindex(columns=expected)

    if features.empty:
        raise ValueError("No URL features were extracted.")

    if features.isnull().any().any():
        raise ValueError("Some extracted URL features are missing.")

    return features


# ============================================================
# MODEL PREDICTION
# ============================================================

def analyze_url(raw_url):
    if model is None:
        raise RuntimeError(
            MODEL_ERROR or "The trained model could not be loaded."
        )

    clean_url = normalise_url(raw_url)
    features = prepare_features(clean_url)

    prediction = model.predict(features)[0]

    # Existing model labels: -1 = phishing, 1 = legitimate.
    is_phishing = str(prediction).strip() in ("-1", "-1.0")

    confidence = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(features)[0]
        classes = list(model.classes_)

        matching_index = next(
            (
                index for index, label in enumerate(classes)
                if str(label) == str(prediction)
            ),
            None,
        )

        if matching_index is not None:
            confidence = float(
                probabilities[matching_index]
            ) * 100

    return is_phishing, confidence, features, clean_url


# ============================================================
# RUN A SCAN
# ============================================================

def run_scan(raw_url):
    try:
        with st.spinner("Analysing URL characteristics..."):
            phishing, confidence, features, clean_url = (
                analyze_url(raw_url)
            )

        result = {
            "url": clean_url,
            "is_phishing": phishing,
            "confidence": confidence,
            "features": features.to_dict(orient="records")[0],
        }

        st.session_state.latest_result = result

        st.session_state.scan_history.insert(
            0,
            {
                "URL": clean_url,
                "Classification": (
                    "Phishing" if phishing else "Legitimate"
                ),
                "Confidence": (
                    f"{confidence:.2f}%"
                    if confidence is not None
                    else "Unavailable"
                ),
            },
        )

        # Retain only the latest 10 scans in this session.
        st.session_state.scan_history = (
            st.session_state.scan_history[:10]
        )

    except Exception as exc:
        st.error(f"Could not analyse this URL: {exc}")


# ============================================================
# DISPLAY THE RESULT
# ============================================================

def show_result(result):
    if not result:
        return

    phishing = result["is_phishing"]

    if phishing:
        st.markdown("""
        <div class="result bad">
            <div class="result-title" style="color:#C73A50">
                POTENTIAL PHISHING URL
            </div>
            <div class="result-copy">
                The model classified this URL as phishing.
                Avoid entering personal information unless you
                independently verify the destination.
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown("""
        <div class="result good">
            <div class="result-title" style="color:#16835D">
                CLASSIFIED AS LEGITIMATE
            </div>
            <div class="result-copy">
                The model classified this URL as legitimate based
                on its extracted features. This does not guarantee
                that the website is safe.
            </div>
        </div>
        """, unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        classification = (
            "PHISHING" if phishing else "LEGITIMATE"
        )

        st.markdown(
            f"""
            <div class="data-box">
                <div class="data-value">{classification}</div>
                <div class="data-label">Model classification</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        confidence = result["confidence"]

        confidence_text = (
            f"{confidence:.2f}%"
            if confidence is not None
            else "Unavailable"
        )

        st.markdown(
            f"""
            <div class="data-box">
                <div class="data-value">{confidence_text}</div>
                <div class="data-label">
                    Model-estimated confidence
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("#### Submitted URL")
    st.code(result["url"], language="text")

    st.markdown("#### Extracted URL features")

    feature_df = pd.DataFrame(
        list(result["features"].items()),
        columns=["Feature", "Value"],
    )

    st.dataframe(
        feature_df,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "This prediction uses the local machine-learning model. "
        "It does not perform a live reputation check or guarantee safety."
    )


# ============================================================
# HEADER AND NAVIGATION
# ============================================================

header_left, header_right = st.columns([2, 3])

with header_left:
    st.markdown(
        '<div class="brand">⌕ Phish<span class="accent">Lens</span></div>'
        '<div class="brand-sub">URL SECURITY INTELLIGENCE</div>',
        unsafe_allow_html=True,
    )

with header_right:
    nav_columns = st.columns(4)

    for column, page in zip(
        nav_columns,
        ["Dashboard", "Scanner", "History", "About"],
    ):
        with column:
            if st.button(
                page,
                key=f"nav_{page}",
                use_container_width=True,
            ):
                st.session_state.page = page
                st.rerun()

st.markdown(
    '<div style="height:1px;background:#DCE5EF;'
    'margin:18px 0 22px"></div>',
    unsafe_allow_html=True,
)


# ============================================================
# DASHBOARD PAGE
# ============================================================

if st.session_state.page == "Dashboard":
    st.markdown(
        """
<div class="hero">
    <div class="hero-title">
        See the link.<br>
        <span class="accent">Spot the threat.</span>
    </div>
    <div class="hero-copy">
        PhishLens is a machine learning-based phishing URL
        detection system designed to identify suspicious links
        and help users make more informed browsing decisions.
    </div>
</div>
        """,
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="eyebrow">URL SCANNER</div>'
        '<div class="section-title">Analyse a website URL</div>'
        '<div class="section-copy">'
        'Enter a URL to receive a model prediction based on its '
        'characteristics. The submitted website is not opened.'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.form("dashboard_scan", clear_on_submit=False):
        url_input = st.text_input(
            "Website URL",
            placeholder="https://example.com",
        )

        submitted = st.form_submit_button(
            "⌕  ANALYSE URL",
            use_container_width=True,
        )

    if submitted:
        run_scan(url_input)

    if st.session_state.latest_result:
        st.markdown("### Latest analysis")
        show_result(st.session_state.latest_result)

    history = st.session_state.scan_history

    phishing_count = sum(
        item["Classification"] == "Phishing"
        for item in history
    )

    legitimate_count = sum(
        item["Classification"] == "Legitimate"
        for item in history
    )

    st.markdown("---")

    st.markdown(
        '<div class="eyebrow">SESSION OVERVIEW</div>'
        '<div class="section-title">Your recent activity</div>'
        '<div class="section-copy">'
        'Counts are based on the recent scans retained in this session.'
        '</div>',
        unsafe_allow_html=True,
    )

    stat_columns = st.columns(3)

    stats = [
        (str(len(history)), "Recent scans retained"),
        (str(phishing_count), "Classified as phishing"),
        (str(legitimate_count), "Classified as legitimate"),
    ]

    for column, (value, label) in zip(stat_columns, stats):
        with column:
            st.markdown(
                f"""
                <div class="stat-card">
                    <div class="stat-value">{value}</div>
                    <div class="stat-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("---")

    st.markdown(
        '<div class="eyebrow">HOW IT WORKS</div>'
        '<div class="section-title">The analysis process</div>',
        unsafe_allow_html=True,
    )

    workflow_columns = st.columns(3)

    workflow = [
        (
            "01",
            "Submit a URL",
            "Enter the website address you want to analyse.",
        ),
        (
            "02",
            "Extract features",
            "The project prepares URL characteristics for the model.",
        ),
        (
            "03",
            "Review the result",
            "Review the predicted classification and extracted features.",
        ),
    ]

    for column, (number, title, description) in zip(
        workflow_columns, workflow
    ):
        with column:
            st.markdown(
                f"""
                <div class="info-box">
                    <div class="info-no">{number} / STEP</div>
                    <div class="info-heading">{title}</div>
                    <div class="info-copy">{description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ============================================================
# SCANNER PAGE
# ============================================================

elif st.session_state.page == "Scanner":

    st.markdown(
        '<div class="eyebrow">URL SCANNER</div>'
        '<div class="section-title">Website address analysis</div>'
        '<div class="section-copy">'
        'Run a prediction using the existing trained model.'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.form("scanner_form", clear_on_submit=False):
        url_input = st.text_input(
            "Website URL",
            placeholder="https://example.com",
        )

        submitted = st.form_submit_button(
            "⌕  ANALYSE URL",
            use_container_width=True,
        )

    if submitted:
        run_scan(url_input)

    if st.session_state.latest_result:
        show_result(st.session_state.latest_result)


# ============================================================
# HISTORY PAGE
# ============================================================

elif st.session_state.page == "History":

    st.markdown(
        '<div class="eyebrow">SESSION RECORDS</div>'
        '<div class="section-title">Recent URL analyses</div>'
        '<div class="section-copy">'
        'History is retained during this Streamlit session only.'
        '</div>',
        unsafe_allow_html=True,
    )

    if st.session_state.scan_history:
        history_df = pd.DataFrame(
            st.session_state.scan_history
        )

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True,
        )

        if st.button("Clear session history"):
            st.session_state.scan_history = []
            st.session_state.latest_result = None
            st.rerun()

    else:
        st.info(
            "No URLs have been analysed in this session yet."
        )


# ============================================================
# ABOUT PAGE
# ============================================================

elif st.session_state.page == "About":

    st.markdown(
        '<div class="eyebrow">ABOUT PHISHLENS</div>'
        '<div class="section-title">'
        'Machine learning-based phishing URL detection'
        '</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "PhishLens is an academic project that uses URL feature "
        "extraction and a locally trained Random Forest classifier "
        "to predict whether a URL resembles phishing or legitimate "
        "examples learned from its training data."
    )

    st.markdown("### Technologies used")

    left, right = st.columns(2)

    with left:
        st.markdown("""
        <div style="background:#FFFFFF;border:1px solid #DCE5EF;
        border-radius:12px;padding:20px">
            <b>Python</b><br>
            <span style="color:#66768A">
                Application logic and URL analysis
            </span><br><br>

            <b>Streamlit</b><br>
            <span style="color:#66768A">
                Dashboard interface
            </span><br><br>

            <b>pandas</b><br>
            <span style="color:#66768A">
                Organising feature values
            </span>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div style="background:#FFFFFF;border:1px solid #DCE5EF;
        border-radius:12px;padding:20px">
            <b>scikit-learn</b><br>
            <span style="color:#66768A">
                Machine-learning tools
            </span><br><br>

            <b>Random Forest</b><br>
            <span style="color:#66768A">
                Classification algorithm
            </span><br><br>

            <b>joblib</b><br>
            <span style="color:#66768A">
                Loading the saved model
            </span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Project limitations")

    st.warning(
        "The current version uses a local model to analyse URL "
        "features. It does not perform live website reputation "
        "checks or guarantee that a website is safe."
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("""
<div class="footer">
    <div class="brand">⌕ Phish<span class="accent">Lens</span></div>
    See the link. Spot the threat.
</div>
""", unsafe_allow_html=True)


# ============================================================
# SETUP WARNINGS
# ============================================================

if model is None:
    st.error(
        "Model loading issue: " + str(MODEL_ERROR)
    )

if FEATURE_IMPORT_ERROR:
    st.error(
        "Feature extractor import issue: "
        + FEATURE_IMPORT_ERROR
    )
