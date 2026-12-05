
import re
import base64
from pathlib import Path

import streamlit as st
import database


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).parent
CSS_FILE = BASE_DIR / "css" / "style.css"
LOGO_FILE = BASE_DIR / "assets" / "logo.png"


# ==================================================
# LOAD CUSTOM LOGO
# ==================================================

if LOGO_FILE.exists():
    logo_base64 = base64.b64encode(
        LOGO_FILE.read_bytes()
    ).decode("utf-8")

    LOGO_HTML = (
        f'<img src="data:image/png;base64,{logo_base64}" '
        'class="pg-logo" alt="PasswordGuard logo">'
    )

    PAGE_ICON = str(LOGO_FILE)

else:
    LOGO_HTML = (
        '<div class="pg-logo-fallback">PG</div>'
    )

    PAGE_ICON = "PG"


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="PasswordGuard | Digital Security",
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==================================================
# LOAD CSS AND HTML
# ==================================================

def load_css():
    if CSS_FILE.exists():
        css = CSS_FILE.read_text(encoding="utf-8")

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )
    else:
        st.error(
            "CSS file not found. Please check the css folder."
        )


def render_html(content):
    """Render HTML directly using Streamlit."""
    st.html(content)


load_css()
database.create_table()


# ==================================================
# PASSWORD ANALYSIS
# ==================================================

def analyze_password(password):

    checks = {
        "At least 12 characters": len(password) >= 12,
        "Contains uppercase letters": bool(
            re.search(r"[A-Z]", password)
        ),
        "Contains lowercase letters": bool(
            re.search(r"[a-z]", password)
        ),
        "Contains numbers": bool(
            re.search(r"[0-9]", password)
        ),
        "Contains special characters": bool(
            re.search(r"[^A-Za-z0-9]", password)
        )
    }

    common_patterns = [
        "123456",
        "12345678",
        "password",
        "qwerty",
        "admin",
        "abc123",
        "111111",
        "000000"
    ]

    has_common_pattern = any(
        pattern in password.lower()
        for pattern in common_patterns
    )

    # Score calculation
    score = 0

    if len(password) >= 12:
        score += 15
    elif len(password) >= 8:
        score += 10

    score += sum(checks.values()) * 15

    if has_common_pattern:
        score -= 15
    else:
        score += 15

    score = max(0, min(score, 100))

    # Strength classification
    if score <= 20:
        strength = "Very Weak"
    elif score <= 40:
        strength = "Weak"
    elif score <= 60:
        strength = "Medium"
    elif score <= 80:
        strength = "Strong"
    else:
        strength = "Very Strong"

    # Recommendations
    recommendations = []

    if len(password) < 12:
        recommendations.append(
            "Use at least 12 characters."
        )

    if not checks["Contains uppercase letters"]:
        recommendations.append(
            "Add uppercase letters."
        )

    if not checks["Contains lowercase letters"]:
        recommendations.append(
            "Add lowercase letters."
        )

    if not checks["Contains numbers"]:
        recommendations.append(
            "Include numbers."
        )

    if not checks["Contains special characters"]:
        recommendations.append(
            "Include special characters."
        )

    if has_common_pattern:
        recommendations.append(
            "Avoid common or predictable password patterns."
        )

    return (
        score,
        strength,
        checks,
        recommendations,
        has_common_pattern
    )


# ==================================================
# NAVIGATION BAR
# ==================================================

render_html(f"""
<nav class="pg-navbar">

    <div class="pg-brand">
        {LOGO_HTML}
        <span>PasswordGuard</span>
    </div>

    <div class="pg-nav-links">
        <a href="#home" class="active">Home</a>
        <a href="#analyzer">Analyzer</a>
        <a href="#features">Features</a>
    </div>

</nav>
""")


# ==================================================
# HERO SECTION
# ==================================================

render_html(f"""
<section class="pg-hero" id="home">

    <div class="pg-hero-content">

        <div class="pg-eyebrow">
            SMART PASSWORD SECURITY
        </div>

        <h1>
            Your Digital Safety,<br>
            One Password at a Time.
        </h1>

        <p>
            Discover password weaknesses, understand security risks
            and build stronger digital habits with PasswordGuard.
        </p>

        <a href="#analyzer" class="pg-hero-button">
            Explore Password Security
            <span>→</span>
        </a>

    </div>

    <div class="pg-orbit">
        <div class="pg-orbit-circle">
            {LOGO_HTML}
        </div>
        <div class="pg-orbit-dot"></div>
    </div>

    <div class="pg-hero-decoration"></div>

</section>
""")


# ==================================================
# FEATURES SECTION
# ==================================================

render_html("""
<div class="pg-section-heading" id="features">

    <div class="pg-eyebrow">
        WHAT WE OFFER
    </div>

    <h2>Smarter Password Protection</h2>

    <p>
        Simple tools to help you understand and improve password security.
    </p>

</div>
""")

features = [
    (
        "Password Analysis",
        "Evaluate password characteristics through multiple security checks."
    ),
    (
        "Risk Detection",
        "Identify common and predictable patterns that may weaken a password."
    ),
    (
        "Smart Suggestions",
        "Receive practical recommendations to improve password security."
    )
]

feature_columns = st.columns(3)

for column, (heading, description) in zip(
    feature_columns, features
):
    with column:
        render_html(f"""
        <div class="pg-card">

            <div class="pg-card-icon">
                {LOGO_HTML}
            </div>

            <h3>{heading}</h3>

            <p>{description}</p>

        </div>
        """)


# ==================================================
# ANALYZER HEADING
# ==================================================

render_html(f"""
<div class="pg-section-heading pg-analyzer-heading"
     id="analyzer">

    <div class="pg-analyzer-logo">
        {LOGO_HTML}
    </div>

    <div class="pg-eyebrow">
        YOUR SECURITY STARTS HERE
    </div>

    <h2>Password Security Analyzer</h2>

    <p>
        Check your password and discover how strong it really is.
    </p>

</div>
""")


# ==================================================
# PASSWORD INPUT PANEL
# ==================================================

with st.container(border=True):

    st.markdown(
        '<div class="pg-input-heading">'
        'Enter your password'
        '</div>',
        unsafe_allow_html=True
    )

    password = st.text_input(
        "Password",
        type="password",
        placeholder="Enter a test password...",
        label_visibility="collapsed",
        key="password_input"
    )

    st.caption(
        "Your password is analyzed locally. "
        "The actual password is never saved in the database."
    )

    analyze_button = st.button(
        "Analyze Password  →",
        type="primary",
        use_container_width=True
    )

    if analyze_button:

        if not password:
            st.warning(
                "Please enter a password first."
            )

        else:

            (
                score,
                strength,
                checks,
                recommendations,
                common_pattern
            ) = analyze_password(password)

            passed_checks = (
                sum(checks.values())
                + int(not common_pattern)
            )

            total_checks = len(checks) + 1

            try:

                # Store analysis results only.
                # Never store the actual password.

                database.save_analysis(
                    score,
                    strength,
                    passed_checks,
                    total_checks
                )

                st.session_state["analysis"] = {
                    "score": score,
                    "strength": strength,
                    "checks": checks,
                    "recommendations": recommendations,
                    "common_pattern": common_pattern
                }

                st.session_state["analysis_message"] = None

            except Exception:

                st.session_state["analysis_message"] = (
                    "The analysis could not be saved to history."
                )


# ==================================================
# ANALYSIS RESULTS
# ==================================================

if st.session_state.get("analysis_message"):

    st.warning(
        st.session_state["analysis_message"]
    )


if "analysis" in st.session_state:

    result = st.session_state["analysis"]

    render_html(f"""
    <div class="pg-result-heading">

        <div class="pg-analyzer-logo">
            {LOGO_HTML}
        </div>

        <div class="pg-eyebrow">
            YOUR PERSONAL REPORT
        </div>

        <h2>Your Security Report</h2>

    </div>
    """)

    score_col, strength_col = st.columns(2)

    with score_col:
        st.metric(
            "Security Score",
            f"{result['score']}/100"
        )

    with strength_col:
        st.metric(
            "Password Strength",
            result["strength"]
        )

    st.progress(result["score"] / 100)

    # Security checklist
    st.markdown("### Security Checklist")

    for check, passed in result["checks"].items():

        if passed:
            st.success(f"✓ {check}")
        else:
            st.error(f"✗ {check}")

    # Common pattern detection
    if result["common_pattern"]:
        st.warning(
            "A common or predictable pattern was detected."
        )
    else:
        st.success(
            "No listed common patterns were detected."
        )

    # Recommendations
    st.markdown("### Security Recommendations")

    if result["recommendations"]:

        for recommendation in result["recommendations"]:
            st.write(f"• {recommendation}")

    else:
        st.success(
            "All listed checks passed!"
        )

    st.caption(
        "This is an educational, rule-based score. "
        "It does not guarantee password security."
    )


# ==================================================
# FOOTER
# ==================================================

render_html(f"""
<footer class="pg-footer">

    <div class="pg-footer-icon">
        {LOGO_HTML}
    </div>

    <h3>PasswordGuard</h3>

    <p>
        Password Security Testing Project
        <span>·</span>
        Protect Your Digital World
    </p>

    <div class="pg-footer-line"></div>

    <small>
        Built for a safer digital experience.
    </small>

</footer>
""")
