import streamlit as st
from PyPDF2 import PdfReader
import pdfplumber
from ats_engine import final_ats_score
from company_matcher import company_match
from interview_predictor import predict_interview
from recruiter_dashboard import rank_candidates

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(page_title="LLM Resume Copilot", layout="wide")
st.title("💼 AI Resume Copilot — Multi Resume System")
st.write("LLM-powered ATS, JD match, roadmap & recruiter intelligence")

# =========================================================
# GEMINI CLIENT
# =========================================================
@st.cache_resource
def init_gemini_client():
    from google import genai
    return genai.Client(api_key="AIzaSyBgERXEZjbg-QDOyP-hscTJdTwaBn2kqOk")

# =========================================================
# MULTI RESUME UPLOAD (GLOBAL)
# =========================================================
uploaded_resumes = st.file_uploader(
    "📄 Upload Resume(s) (Used across all tabs)",
    type=["pdf"],
    accept_multiple_files=True
)

if uploaded_resumes:
    resume_store = {}

    for file in uploaded_resumes:
        text=""
        try:
            reader = PdfReader(file)
            text = "".join(page.extract_text() or "" for page in reader.pages)
        except:
            pass
        if not text.strip():
            try:
                 with pdfplumber.open(file) as pdf:
                    for page in pdf.pages:
                        text += page.extract_text() or ""
            except:
                pass
        resume_store[file.name]=text
        if not text.strip():
            st.warning(f"{file.name} text extraction weak (scanned/image resume). ATS may be limited.")

    # Save globally for all tabs
    st.session_state["resumes"] = resume_store

    st.success(f"{len(resume_store)} resume(s) loaded successfully")   
               
        
# =========================================================
# FETCH RESUMES
# =========================================================
resumes = st.session_state.get("resumes", {})

# =========================================================
# TABS
# =========================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📄 Resume Analyzer",
    "🎯 JD Matcher",
    "📈 Skill Gap Roadmap",
    "✍️ Candidate Improver",
    "🧑‍💼 Recruiter View"
])

# =========================================================
# TAB 1 — RESUME ANALYZER
# =========================================================
# with tab1:

#     st.header("Resume Analyzer")

#     if not resumes:
#         st.warning("Upload resume(s) at top first.")
#     else:
#         selected_name = st.selectbox(
#             "Select Resume",
#             list(resumes.keys()),
#             key="analyzer_resume_select"
#         )
#         #selected_name = st.selectbox("Select Resume", list(resumes.keys()), key="analyzer")
#         resume_text = resumes[selected_name]

#         ats = final_ats_score(resume_text)

#         st.subheader("📊 Hybrid ATS Breakdown")
#         col1, col2 = st.columns(2)
#         with col1:
#             st.metric("Final Score", f"{ats['final_score']}%")
#             st.metric("Keyword Score", f"{ats['keyword_score']}%")
        
#         with col2:
#             st.metric("Formatting Score", f"{ats['formatting_score']}%")
#             st.metric("Recruiter Weight", f"{ats['recruiter_weight']}%")

#         st.divider()
#         # st.write("Final Score:", ats["final_score"])
#         # st.write("Keyword Score:", ats["keyword_score"])
#         # st.write("Formatting Score:", ats["formatting_score"])
#         # st.write("Recruiter Weight:", ats["recruiter_weight"])

#         if st.button("Analyze Resume with AI"):
#             with st.spinner("Analyzing resume..."):
#                 try:
#                     client = init_gemini_client()

#                     prompt = f"""
# nalyze this resume and provide the following in clear structured format:

# 1. Strengths (3 concise bullets)
# 2. Missing skills for software/IT roles
# 3. ATS optimization tips
# 4. Project suggestions
# 5. Skill extraction (list all skills mentioned)
# 6. Suggested job roles
# 7. Job match percentage for each suggested role
# 8. Skill gap roadmap (skills to learn and recommended learning path)
# 9. ATS Score: <number only>

# Resume:
# {resume_text[:5000]}
# """

#                     response = client.models.generate_content(
#                         model="gemini-2.5-flash",
#                         contents=prompt
#                     )

#                     st.write(response.text)

#                 except Exception as e:
#                     st.error(f"AI Error: {e}")
# with tab1:

#     st.header("Resume Analyzer")

#     resumes = st.session_state.get("resumes", {})

#     if not resumes:
#         st.warning("Upload resume(s) at top first.")
#     else:
#         selected_name = st.selectbox(
#             "Select Resume",
#             list(resumes.keys()),
#             key="analyzer_resume_select"
#         )

#         resume_text = resumes[selected_name]

#         # ===== ATS CALCULATION =====
#         ats = final_ats_score(resume_text)

#         st.subheader("📊 Hybrid ATS Breakdown")

#         col1, col2 = st.columns(2)

#         with col1:
#             st.metric("Final Score", f"{ats['final_score']}%")
#             st.metric("Keyword Score", f"{ats['keyword_score']}%")

#         with col2:
#             st.metric("Formatting Score", f"{ats['formatting_score']}%")
#             st.metric("Recruiter Weight", f"{ats['recruiter_weight']}%")

#         st.divider()

#         # ===== AI ANALYSIS =====
#         if st.button("Analyze Resume with AI", key=f"ai_{selected_name}"):

#             with st.spinner("Analyzing resume..."):
#                 try:
#                     client = init_gemini_client()

#                     prompt = f"""
# Analyze this resume and provide:

# 1. Strengths
# 2. Missing skills
# 3. ATS optimization tips
# 4. Project suggestions
# 5. Skill extraction
# 6. Suggested job roles
# 7. Job match %
# 8. Skill roadmap
# 9. ATS Score

# Resume:
# {resume_text[:5000]}
# """

#                     response = client.models.generate_content(
#                         model="gemini-2.5-flash",
#                         contents=prompt
#                     )

#                     st.write(response.text)

#                 except Exception as e:
#                     st.error(f"AI Error: {e}")
with tab1:

    st.header("Resume Analyzer")

    resumes = st.session_state.get("resumes", {})

    if not resumes:
        st.warning("Upload resume(s) at top first.")
    else:
        selected_name = st.selectbox(
            "Select Resume",
            list(resumes.keys()),
            key="analyzer_resume_select"
        )

        resume_text = resumes[selected_name]

        # ---------- BUTTON TO GENERATE ATS ----------
        if st.button("Generate Hybrid ATS Breakdown", key=f"ats_btn_{selected_name}"):

            ats = final_ats_score(resume_text)

            st.session_state["ats_result"] = ats
            st.session_state["ats_resume"] = selected_name

        # ---------- SHOW ATS ONLY AFTER BUTTON CLICK ----------
        if (
            "ats_result" in st.session_state and
            st.session_state.get("ats_resume") == selected_name
        ):
            ats = st.session_state["ats_result"]

            st.subheader("📊 Hybrid ATS Breakdown")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Final Score", f"{ats['final_score']}%")
                st.metric("Keyword Score", f"{ats['keyword_score']}%")

            with col2:
                st.metric("Formatting Score", f"{ats['formatting_score']}%")
                st.metric("Recruiter Weight", f"{ats['recruiter_weight']}%")

            st.divider()

        # ---------- AI ANALYSIS ----------
        if st.button("Analyze Resume with AI", key=f"ai_{selected_name}"):

            with st.spinner("Analyzing resume..."):
                try:
                    client = init_gemini_client()

                    prompt = f"""
Analyze this resume and provide:

1. Strengths
2. Missing skills
3. ATS optimization tips
4. Project suggestions
5. Skill extraction
6. Suggested job roles
7. Job match %
8. Skill roadmap
9. ATS Score

Resume:
{resume_text[:5000]}
"""

                    response = client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=prompt
                    )

                    st.write(response.text)

                except Exception as e:
                    st.error(f"AI Error: {e}")


# =========================================================
# TAB 2 — JD MATCHER
# =========================================================
with tab2:

    st.header("🎯 Resume vs Job Description Matcher")

    if not resumes:
        st.warning("Upload resume(s) at top first.")
    else:
        selected_name = st.selectbox("Select Resume", list(resumes.keys()), key="jd")
        resume_text = resumes[selected_name]

        jd_text = st.text_area("Paste Job Description")
        company = st.selectbox("Target Company", ["TCS","Infosys","Google","Amazon","Startup"])

        if st.button("Match Resume with JD"):
            score, matched = company_match(resume_text, company)

            st.subheader("🏢 Company-Specific Match")
            st.write("Match Score:", score, "%")
            st.write("Matched Skills:", ", ".join(matched) if matched else "None")

            try:
                client = init_gemini_client()

                prompt = f"""
Compare resume & JD.

Provide:
- Match %
- Missing skills
- Suggestions

Resume:
{resume_text[:4000]}

JD:
{jd_text}
"""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )

                st.write(response.text)

            except Exception as e:
                st.error(e)

# =========================================================
# TAB 3 — SKILL GAP ROADMAP
# =========================================================
with tab3:

    st.header("📈 Skill Gap Learning Roadmap")

    if not resumes:
        st.warning("Upload resume(s) at top first.")
    else:
        selected_name = st.selectbox("Select Resume", list(resumes.keys()), key="roadmap")
        resume_text = resumes[selected_name]

        role = st.selectbox("Target Role", [
            "Software Engineer","Software Developer","Web Developer",
            "Frontend Developer","Backend Developer","Data Analyst",
            "AI Engineer","Fullstack Developer","Java Developer","ML Engineer"
        ])

        if st.button("Generate Skill Roadmap"):
            try:
                client = init_gemini_client()

                prompt = f"""
Create roadmap for role: {role}

Based on resume:
{resume_text[:4000]}

Provide:
- Skills to learn
- Tools
- Courses
- Learning order
"""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )

                st.write(response.text)

            except Exception as e:
                st.error(e)

# =========================================================
# TAB 4 — CANDIDATE IMPROVER
# =========================================================
with tab4:

    st.header("✍️ Candidate Resume Improver")

    if not resumes:
        st.warning("Upload resume(s) at top first.")
    else:
        selected_name = st.selectbox("Select Resume", list(resumes.keys()), key="improver")
        resume_text = resumes[selected_name]

        if st.button("Improve Resume"):
            try:
                client = init_gemini_client()

                prompt = f"""
Improve this resume for placements.
Make it ATS optimized.
Use strong action verbs.

Resume:
{resume_text[:6000]}
"""

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )

                st.write(response.text)

            except Exception as e:
                st.error(e)

# =========================================================
# TAB 5 — RECRUITER DASHBOARD
# =========================================================
with tab5:

    st.header("🧑‍💼 Recruiter Dashboard")

    if not resumes:
        st.warning("Upload resumes first.")
    else:
        candidates = []

        for name, text in resumes.items():
            ats = final_ats_score(text)
            interview_pred = predict_interview(text)

            candidates.append({
                "name": name,
                "score": ats["final_score"],
                "interview": interview_pred
            })

        ranking = sorted(candidates, key=lambda x: x["score"], reverse=True)

        st.subheader("📊 Candidate Ranking")

        for i, cand in enumerate(ranking, start=1):
            st.write(f"{i}. {cand['name']} — {cand['score']}%")
