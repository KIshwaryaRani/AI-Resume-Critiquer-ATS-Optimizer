
import streamlit as st
import PyPDF2
import io
import os
import json
import html
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv

# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(dotenv_path=BASE_DIR / ".env", override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

st.set_page_config(
    page_title="ResumeAI | ATS Optimizer",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =====================================================
# ANIMATED WEBSITE CSS
# =====================================================

st.markdown("""
<style>

/* Import fonts */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* Main background */
.stApp {
    background:
        radial-gradient(ellipse at 10% 10%, rgba(112, 55, 255, 0.22), transparent 40%),
        radial-gradient(ellipse at 90% 20%, rgba(0, 200, 255, 0.15), transparent 40%),
        radial-gradient(ellipse at 50% 100%, rgba(236, 72, 153, 0.12), transparent 45%),
        #090b18;
    color: #f8fafc;
    font-family: 'DM Sans', sans-serif;
}

/* Animated background glow */
.stApp::before {
    content: "";
    position: fixed;
    top: -20%;
    left: -10%;
    width: 500px;
    height: 500px;
    background: rgba(124, 58, 237, 0.13);
    filter: blur(120px);
    border-radius: 50%;
    animation: floatGlow 10s ease-in-out infinite alternate;
    pointer-events: none;
    z-index: 0;
}

.stApp::after {
    content: "";
    position: fixed;
    bottom: -20%;
    right: -10%;
    width: 500px;
    height: 500px;
    background: rgba(14, 165, 233, 0.12);
    filter: blur(130px);
    border-radius: 50%;
    animation: floatGlow 12s ease-in-out infinite alternate-reverse;
    pointer-events: none;
    z-index: 0;
}

@keyframes floatGlow {
    from { transform: translate(0, 0) scale(1); }
    to { transform: translate(100px, 60px) scale(1.3); }
}

/* Main content */
.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 4rem;
    position: relative;
    z-index: 1;
}

/* Typography */
h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #ffffff !important;
}

p, label, li, span {
    font-family: 'DM Sans', sans-serif;
}

.stMarkdown p {
    color: #b8c0d9;
}

/* Hero section */
.hero {
    text-align: center;
    padding: 42px 20px 38px 20px;
    margin-bottom: 28px;
    border-radius: 26px;
    background: linear-gradient(
        135deg,
        rgba(124, 58, 237, 0.16),
        rgba(14, 165, 233, 0.10),
        rgba(236, 72, 153, 0.10)
    );
    border: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 15px 60px rgba(0,0,0,0.25);
    animation: fadeUp 0.9s ease;
}

.hero-tag {
    display: inline-block;
    padding: 8px 16px;
    border-radius: 30px;
    background: rgba(139, 92, 246, 0.18);
    border: 1px solid rgba(167, 139, 250, 0.35);
    color: #c4b5fd;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 18px;
}

.hero h1 {
    font-size: clamp(32px, 5vw, 54px);
    font-weight: 800;
    letter-spacing: -2px;
    background: linear-gradient(
        90deg,
        #ffffff,
        #c4b5fd,
        #67e8f9,
        #f0abfc
    );
    background-size: 250% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: gradientMove 5s linear infinite;
}

@keyframes gradientMove {
    to { background-position: 250% center; }
}

.hero p {
    font-size: 16px;
    color: #aeb8d5;
    margin-top: 12px;
}

/* Section headings */
.section-heading {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 21px;
    font-weight: 700;
    color: #f8fafc;
    margin: 12px 0 18px 0;
}

/* Glass containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(19, 23, 45, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 20px;
    padding: 20px;
    backdrop-filter: blur(18px);
    box-shadow: 0 12px 35px rgba(0,0,0,0.18);
    transition: all 0.3s ease;
}

div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(139, 92, 246, 0.45);
    box-shadow: 0 15px 40px rgba(124,58,237,0.12);
}

/* Input labels */
.stTextInput label,
.stTextArea label,
.stFileUploader label {
    color: #dce4fa !important;
    font-weight: 600 !important;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea {
    background: rgba(9, 13, 30, 0.9) !important;
    color: #ffffff !important;
    border: 1px solid rgba(148,163,184,0.25) !important;
    border-radius: 12px !important;
    padding: 12px !important;
    transition: all 0.3s ease;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #a78bfa !important;
    box-shadow: 0 0 0 2px rgba(139,92,246,0.18) !important;
}

/* Placeholder */
input::placeholder,
textarea::placeholder {
    color: #64748b !important;
}

/* File uploader */
div[data-testid="stFileUploader"] {
    background: rgba(124,58,237,0.08);
    border: 1px dashed rgba(167,139,250,0.55);
    border-radius: 16px;
    padding: 12px;
    transition: all 0.3s ease;
}

div[data-testid="stFileUploader"]:hover {
    background: rgba(124,58,237,0.15);
    border-color: #c4b5fd;
}

/* Buttons */
.stButton > button {
    width: 100%;
    min-height: 48px;
    border: none !important;
    border-radius: 13px !important;
    color: #ffffff !important;
    font-weight: 700 !important;
    font-size: 15px !important;
    background: linear-gradient(100deg, #7c3aed, #6366f1, #0891b2) !important;
    background-size: 200% auto !important;
    box-shadow: 0 7px 25px rgba(124,58,237,0.3);
    transition: all 0.35s ease !important;
}

.stButton > button:hover {
    background-position: right center !important;
    transform: translateY(-3px);
    box-shadow: 0 12px 30px rgba(99,102,241,0.4);
}

/* Metric cards */
div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        rgba(30, 41, 75, 0.9),
        rgba(20, 24, 48, 0.9)
    );
    border: 1px solid rgba(129,140,248,0.25);
    border-radius: 18px;
    padding: 20px;
    transition: all 0.3s ease;
    animation: fadeUp 0.7s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    border-color: #a78bfa;
    box-shadow: 0 10px 30px rgba(124,58,237,0.2);
}

div[data-testid="stMetricLabel"] {
    color: #a5b4fc !important;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 800;
}

/* Progress bars */
div[data-testid="stProgress"] > div {
    background: rgba(255,255,255,0.08);
    border-radius: 20px;
    height: 11px;
}

div[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, #8b5cf6, #06b6d4, #ec4899);
    border-radius: 20px;
    background-size: 200% 100%;
    animation: progressGlow 3s linear infinite;
}

@keyframes progressGlow {
    from { background-position: 0% 0%; }
    to { background-position: 200% 0%; }
}

/* Expanders */
div[data-testid="stExpander"] {
    background: rgba(30,41,75,0.55);
    border: 1px solid rgba(148,163,184,0.2);
    border-radius: 13px;
    margin-bottom: 10px;
}

div[data-testid="stExpander"] summary {
    color: #e0e7ff !important;
    font-weight: 600;
}

/* Alerts */
div[data-testid="stAlert"] {
    border-radius: 13px;
}

/* Divider */
hr {
    border-color: rgba(148,163,184,0.17) !important;
}

/* Custom score cards */
.score-card {
    background: linear-gradient(145deg, #1e2443, #13172d);
    border: 1px solid rgba(167,139,250,0.25);
    padding: 22px 12px;
    border-radius: 18px;
    text-align: center;
    transition: all 0.3s ease;
    animation: fadeUp 0.7s ease;
}

.score-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 30px rgba(139,92,246,0.2);
}

.score-number {
    font-size: 35px;
    font-weight: 800;
    font-family: 'Space Grotesk', sans-serif;
    background: linear-gradient(90deg, #c4b5fd, #67e8f9);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.score-label {
    color: #a5b4fc;
    font-size: 13px;
    margin-top: 7px;
    font-weight: 600;
}

.rating {
    font-size: 23px;
    font-weight: 800;
    color: #86efac;
    margin-top: 8px;
}

/* Keyword badges */
.keyword {
    display: inline-block;
    background: rgba(16,185,129,0.12);
    color: #6ee7b7;
    border: 1px solid rgba(52,211,153,0.3);
    padding: 7px 13px;
    border-radius: 30px;
    margin: 5px 4px;
    font-size: 13px;
    font-weight: 600;
    transition: all 0.25s ease;
}

.keyword:hover {
    background: rgba(16,185,129,0.25);
    transform: translateY(-2px);
}

/* Feedback card */
.feedback-card {
    background: linear-gradient(
        135deg,
        rgba(124,58,237,0.13),
        rgba(14,165,233,0.09)
    );
    border: 1px solid rgba(167,139,250,0.25);
    border-radius: 16px;
    padding: 22px;
    line-height: 1.8;
    color: #dbeafe;
}

/* Footer */
.footer {
    text-align: center;
    color: #64748b;
    font-size: 12px;
    padding: 30px 0 10px 0;
}

/* Animations */
@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(18px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Mobile responsiveness */
@media (max-width: 768px) {
    .block-container {
        padding: 1rem;
    }

    .hero {
        padding: 28px 12px;
    }

    .hero h1 {
        font-size: 32px;
    }
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# HERO
# =====================================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">✦ AI POWERED RESUME INTELLIGENCE</div>
    <h1>ResumeAI Optimizer</h1>
    <p>Build a stronger resume. Beat ATS filters. Get closer to your dream job.</p>
</div>
""", unsafe_allow_html=True)

# =====================================================
# API CONFIGURATION
# =====================================================

if not GROQ_API_KEY:
    st.error("Groq API key not found. Check your .env file.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)

# =====================================================
# RESUME EXTRACTION
# =====================================================

def extract_resume_text(uploaded_file):

    extension = uploaded_file.name.split(".")[-1].lower()

    if extension == "pdf":

        reader = PyPDF2.PdfReader(
            io.BytesIO(uploaded_file.getvalue())
        )

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text

    elif extension == "txt":

        return uploaded_file.getvalue().decode(
            "utf-8",
            errors="ignore"
        )

    raise ValueError("Unsupported file format.")


# =====================================================
# AI RESUME ANALYSIS
# =====================================================

def analyze_resume(resume_text, job_role, job_description):

    system_prompt = """
You are an expert ATS resume analyzer and technical recruiter.

Analyze the resume against the target job role and job description.

Return exactly one valid JSON object with these keys:

{
    "ats_score": 80,
    "formatting_score": 85,
    "tier_rating": "GOOD",
    "matched_keywords": ["Python", "SQL"],
    "missing_keywords_mapping": {
        "add_to_skills": [],
        "add_to_projects": [],
        "add_to_summary": []
    },
    "critique": "Detailed resume feedback."
}

Rules:
1. Scores must be integers from 0 to 100.
2. Rating must be EXCELLENT, GOOD, AVERAGE, BAD, or VERY BAD.
3. Keyword fields must be arrays of strings.
4. Critique must be a string.
5. Return JSON only without Markdown.
6. Never invent candidate skills or experience.
7. Missing keywords should be relevant to the job.
8. Do not suggest claiming a skill without evidence.
9. If a skill is missing, explain that the candidate should
   learn or demonstrate it before adding it to the resume.
10. If no job description is supplied, evaluate against the role.
"""

    user_prompt = f"""
TARGET JOB ROLE:
{job_role}

JOB DESCRIPTION:
{job_description if job_description.strip() else "Not provided"}

CANDIDATE RESUME:
{resume_text}

Analyze the candidate's resume and return the JSON result.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2,
        max_tokens=2500
    )

    response_text = response.choices[0].message.content

    if not response_text:
        raise ValueError("AI returned an empty response.")

    response_text = response_text.strip()

    if response_text.startswith("```"):
        response_text = response_text.replace("```json", "", 1)
        response_text = response_text.replace("```", "").strip()

    start = response_text.find("{")
    end = response_text.rfind("}")

    if start == -1 or end == -1:
        raise ValueError("AI did not return valid JSON.")

    return json.loads(response_text[start:end + 1])


# =====================================================
# MAIN APPLICATION
# =====================================================

left, right = st.columns([0.9, 1.6], gap="large")

# =====================================================
# LEFT SIDE - INPUT PANEL
# =====================================================

with left:

    with st.container(border=True):

        st.markdown(
            '<div class="section-heading">📄 Upload Your Resume</div>',
            unsafe_allow_html=True
        )

        uploaded_file = st.file_uploader(
            "Choose your resume",
            type=["pdf", "txt"],
            help="Upload a PDF or TXT resume."
        )

        if uploaded_file:
            st.success(f"✓ {uploaded_file.name}")

        st.markdown("---")

        st.markdown(
            '<div class="section-heading">🎯 Target Job Details</div>',
            unsafe_allow_html=True
        )

        job_role = st.text_input(
            "Target job role",
            placeholder="Example: AI Engineer"
        )

        job_description = st.text_area(
            "Job description",
            placeholder="Paste the job description here...",
            height=200
        )

        st.markdown("")

        analyze_button = st.button(
            "✨ Analyze My Resume",
            use_container_width=True
        )

    st.markdown("""
    <div style="
        text-align:center;
        padding:20px 8px;
        color:#94a3b8;
        font-size:13px;
    ">
        <span style="color:#c4b5fd;">✦</span>
        AI-powered analysis
        &nbsp; • &nbsp;
        ATS optimization
        &nbsp; • &nbsp;
        Career insights
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# RIGHT SIDE - RESULTS
# =====================================================

with right:

    st.markdown(
        '<div class="section-heading">📊 Resume Intelligence Dashboard</div>',
        unsafe_allow_html=True
    )

    if analyze_button:

        if uploaded_file is None:
            st.warning("Please upload your resume.")

        elif not job_role.strip():
            st.warning("Please enter your target job role.")

        else:

            try:

                with st.spinner(
                    "✨ AI is reviewing your resume..."
                ):

                    resume_text = extract_resume_text(uploaded_file)

                    if not resume_text.strip():
                        st.error(
                            "No readable text found in the file. "
                            "Please upload a text-based PDF or TXT."
                        )
                        st.stop()

                    result = analyze_resume(
                        resume_text,
                        job_role,
                        job_description
                    )

                ats_score = max(
                    0, min(100, int(result.get("ats_score", 0)))
                )

                formatting_score = max(
                    0, min(100, int(result.get("formatting_score", 0)))
                )

                tier_rating = str(
                    result.get("tier_rating", "AVERAGE")
                ).upper()

                st.success("Your resume analysis is complete!")

                # SCORE CARDS

                score1, score2, score3 = st.columns(3)

                with score1:
                    st.markdown(f"""
                    <div class="score-card">
                        <div class="score-number">{ats_score}%</div>
                        <div class="score-label">ATS SCORE</div>
                    </div>
                    """, unsafe_allow_html=True)

                with score2:
                    st.markdown(f"""
                    <div class="score-card">
                        <div class="score-number">{formatting_score}%</div>
                        <div class="score-label">FORMATTING SCORE</div>
                    </div>
                    """, unsafe_allow_html=True)

                with score3:
                    st.markdown(f"""
                    <div class="score-card">
                        <div class="rating">{html.escape(tier_rating)}</div>
                        <div class="score-label">RESUME RATING</div>
                    </div>
                    """, unsafe_allow_html=True)

                # SCORE OVERVIEW

                st.markdown("---")
                st.markdown("### 📈 Performance Overview")

                st.write(f"**ATS Compatibility — {ats_score}%**")
                st.progress(ats_score)

                st.write(
                    f"**Resume Formatting — {formatting_score}%**"
                )
                st.progress(formatting_score)

                # MATCHED KEYWORDS

                st.markdown("---")
                st.markdown("### ✅ Matched Keywords")

                matched_keywords = result.get(
                    "matched_keywords", []
                )

                if matched_keywords:

                    keyword_html = "".join(
                        f'<span class="keyword">{html.escape(str(word))}</span>'
                        for word in matched_keywords
                    )

                    st.markdown(
                        f'<div>{keyword_html}</div>',
                        unsafe_allow_html=True
                    )

                else:
                    st.info("No matching keywords identified.")

                # MISSING KEYWORDS

                st.markdown("---")
                st.markdown("### 💡 Improvement Suggestions")

                missing = result.get(
                    "missing_keywords_mapping", {}
                )

                if not isinstance(missing, dict):
                    missing = {}

                skills = missing.get("add_to_skills", [])
                projects = missing.get("add_to_projects", [])
                summary = missing.get("add_to_summary", [])

                with st.expander("🛠️ Skills Section", expanded=True):

                    if skills:
                        for item in skills:
                            st.write(f"• {item}")
                    else:
                        st.write("No specific suggestions.")

                with st.expander("💻 Projects Section"):

                    if projects:
                        for item in projects:
                            st.write(f"• {item}")
                    else:
                        st.write("No specific suggestions.")

                with st.expander("📝 Professional Summary"):

                    if summary:
                        for item in summary:
                            st.write(f"• {item}")
                    else:
                        st.write("No specific suggestions.")

                # RECRUITER FEEDBACK

                st.markdown("---")
                st.markdown("### 👨‍💼 Recruiter Insights")

                critique = result.get(
                    "critique",
                    "No recruiter feedback available."
                )

                st.markdown(
                    f'<div class="feedback-card">{html.escape(str(critique))}</div>',
                    unsafe_allow_html=True
                )

                # DISCLAIMER

                st.markdown("---")

                st.caption(
                    "✦ AI-generated estimates for guidance only. "
                    "Actual ATS results may differ depending on "
                    "the employer's recruitment software."
                )

            except json.JSONDecodeError:
                st.error(
                    "AI returned an invalid JSON response. "
                    "Please try again."
                )

            except Exception as error:
                st.error(f"Analysis error: {str(error)}")

    else:

        st.markdown("""
        <div style="
            background:linear-gradient(
                135deg,
                rgba(124,58,237,0.14),
                rgba(14,165,233,0.10)
            );
            border:1px solid rgba(167,139,250,0.25);
            border-radius:20px;
            padding:35px 25px;
            text-align:center;
            animation:fadeUp 0.8s ease;
        ">
            <div style="font-size:55px; margin-bottom:15px;">
                ✨
            </div>
            <h2 style="font-size:25px;">
                Your Career Upgrade Starts Here
            </h2>
            <p style="color:#a5b4fc; line-height:1.8;">
                Upload your resume and let AI analyze your skills,
                ATS compatibility and job readiness.
            </p>
            <div style="
                display:flex;
                justify-content:center;
                gap:10px;
                flex-wrap:wrap;
                margin-top:25px;
            ">
                <span class="keyword">ATS Analysis</span>
                <span class="keyword">AI Insights</span>
                <span class="keyword">Keyword Matching</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("")

        feature1, feature2 = st.columns(2)

        with feature1:
            st.markdown("""
            <div class="score-card">
                <div style="font-size:27px;">🎯</div>
                <div style="color:#fff;font-weight:700;">
                    ATS Score
                </div>
                <div class="score-label">
                    Check resume compatibility
                </div>
            </div>
            """, unsafe_allow_html=True)

        with feature2:
            st.markdown("""
            <div class="score-card">
                <div style="font-size:27px;">🧠</div>
                <div style="color:#fff;font-weight:700;">
                    AI Feedback
                </div>
                <div class="score-label">
                    Get recruiter insights
                </div>
            </div>
            """, unsafe_allow_html=True)


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    <div style="margin-bottom:8px;color:#a78bfa;font-weight:700;">
        ✦ ResumeAI Optimizer
    </div>
    Built with Python • Streamlit • Groq AI
    <br>
    Helping candidates build better resumes.
</div>
""", unsafe_allow_html=True)
