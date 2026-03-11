import streamlit as st
from PyPDF2 import PdfReader
import pdfplumber
from ats_engine import final_ats_score
from company_matcher import company_match
from interview_predictor import predict_interview
from ats_predictor import predict_ats
from resume_analyzer import analyze_resume

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(page_title="LLM Resume Copilot", layout="wide")
st.title("💼 Multi-Resume ATS Analyzer & Recruiter Dashboard")
st.write("LLM-powered ATS, JD match, roadmap & recruiter intelligence")

# =========================================================
# GEMINI CLIENT
# =========================================================


# =========================================================
# UPLOAD RESUMES
# =========================================================
uploaded_resumes = st.file_uploader(
    "📄 Upload Resume(s)",
    type=["pdf"],
    accept_multiple_files=True
)

# =========================================================
# EXTRACT TEXT + STORE IN SESSION
# =========================================================
if uploaded_resumes:

    resume_store = {}

    for file in uploaded_resumes:
        text = ""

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

        resume_store[file.name] = text

        if not text.strip():
            st.warning(f"{file.name} text extraction weak (scanned/image resume).")

    st.session_state["resumes"] = resume_store
    st.success(f"{len(resume_store)} resume(s) loaded successfully")

# =========================================================
# FETCH RESUMES FROM SESSION
# =========================================================
resumes = st.session_state.get("resumes")

# =========================================================
# ROLE SELECTION
# =========================================================
user_role = None

if resumes:
    user_role = st.radio(
        "👤 Select User Type",
        ["Student", "Recruiter"],
        horizontal=True
    )

# =========================================================
# IF NO RESUME
# =========================================================
if not resumes:
    st.info("Upload resume(s) to continue.")

# =========================================================
# STUDENT DASHBOARD (4 TABS)
# =========================================================
elif user_role == "Student":

    tab1, tab2, tab3, tab4 = st.tabs([
        "📄 Resume Analyzer",
        "🎯 JD Matcher",
        "📈 Skill Gap Roadmap",
        "✍️ Candidate Improver"
    ])

    # ========================= TAB 1 =========================
    with tab1:
        st.header("Resume Analyzer")

        selected_name = st.selectbox("Select Resume", list(resumes.keys()), key="analyzer")
        resume_text = resumes[selected_name]

        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            run_hybrid = st.button("⚡ Generate Hybrid ATS")
        with col_btn2:
            run_ai = st.button("🔍 Analyze Resume with AI")

        # ── Hybrid ATS ──────────────────────────────────────
        if run_hybrid:
            ats = final_ats_score(resume_text)
            c1, c2 = st.columns(2)
            with c1:
                st.metric("Final Score",      f"{ats['final_score']}%")
                st.metric("Keyword Score",    f"{ats['keyword_score']}%")
            with c2:
                st.metric("Formatting Score", f"{ats['formatting_score']}%")
                st.metric("Recruiter Weight", f"{ats['recruiter_weight']}%")

        # ── Deep AI Analysis ────────────────────────────────
        if run_ai:
            from resume_analyzer import analyze_resume

            with st.spinner("Running deep analysis..."):
                result = analyze_resume(resume_text)

            # ── 1. Skill Extraction ──
            st.subheader("1️⃣ Skill Extraction")
            s = result["skills"]
            cols = st.columns(3)
            with cols[0]:
                st.markdown("**Languages**")
                st.write(", ".join(s["languages"]) or "None detected")
                st.markdown("**Databases**")
                st.write(", ".join(s["databases"]) or "None detected")
            with cols[1]:
                st.markdown("**Web / Frameworks**")
                st.write(", ".join(s["web"]) or "None detected")
                st.markdown("**Tools**")
                st.write(", ".join(s["tools"]) or "None detected")
            with cols[2]:
                st.markdown("**AI / ML**")
                st.write(", ".join(s["ai_ml"]) or "None detected")
                st.markdown("**Core Concepts**")
                st.write(", ".join(s["concepts"]) or "None detected")

            st.divider()

            # ── 2. Strengths ──
            st.subheader("2️⃣ Strengths")
            for strength in result["strengths"]:
                st.success(f"✅ {strength}")

            st.divider()

            # ── 3. Missing Skills ──
            st.subheader("3️⃣ Missing Skills")
            for skill, reason in result["missing"]:
                with st.expander(f"⚠️ {skill}"):
                    st.write(reason)

            st.divider()

            # ── 4. ATS Optimization Tips ──
            st.subheader("4️⃣ ATS Optimization Tips")
            for tip in result["ats_tips"]:
                st.info(f"💡 {tip}")

            st.divider()

            # ── 5. Project Suggestions ──
            st.subheader("5️⃣ Project Suggestions")
            for proj in result["project_suggestions"]:
                with st.expander(f"🛠️ {proj['title']}"):
                    st.write(proj["desc"])

            st.divider()

            # ── 6. Suggested Job Roles ──
            st.subheader("6️⃣ Suggested Job Roles")
            for role, reason in result["roles"]:
                st.markdown(f"**🎯 {role}** — {reason}")

            st.divider()

            # ── 7. Job Match % ──
            st.subheader("7️⃣ Job Match %")
            match = result["match_score"]
            st.progress(match / 100)
            if match >= 80:
                st.success(f"🔥 {match}% match — Strong candidate for most intern/entry-level roles.")
            elif match >= 60:
                st.warning(f"📈 {match}% match — Good base, a few gaps to address.")
            else:
                st.error(f"⚠️ {match}% match — Resume needs significant improvements.")

            st.divider()

            # ── 8. Skill Roadmap ──
            st.subheader("8️⃣ Skill Roadmap")
            for period, steps in result["roadmap"].items():
                if steps:
                    st.markdown(f"**📅 {period}**")
                    for step in steps:
                        st.write(f"→ {step}")

            st.divider()

            # ── 9. ATS Score ──
            st.subheader("9️⃣ ATS Score")
            ats_score = result["ats_score"]
            st.progress(ats_score / 100)
            if ats_score >= 85:
                st.success(f"🏆 {ats_score}/100 — Excellent ATS compatibility.")
            elif ats_score >= 70:
                st.warning(f"📊 {ats_score}/100 — Good score, targeted improvements will push it higher.")
            else:
                st.error(f"🚨 {ats_score}/100 — Needs keyword and content improvements.")


    # ========================= TAB 2 =========================
    with tab2:
        st.header("🎯 JD Matcher")

        selected_name = st.selectbox("Select Resume", list(resumes.keys()), key="jd")
        resume_text = resumes[selected_name]

        col1, col2 = st.columns([2, 1])

        with col1:
            jd_text = st.text_area(
                "📋 Paste Job Description",
                height=200,
                placeholder="Paste the full job description here..."
            )

        with col2:
            company = st.selectbox("🏢 Target Company", [
                "General", "Google", "Amazon", "Microsoft",
                "TCS", "Infosys", "Wipro", "Flipkart", "Startup"
            ])
            st.info("💡 Select a company to get role-specific skill requirements on top of JD matching.")

        if st.button("🔍 Match Resume to JD"):

            if not jd_text.strip():
                st.warning("Please paste a job description first.")
            else:
                result = company_match(resume_text, jd_text, company)

                # ── Score Overview ──
                st.divider()
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.metric("🎯 Final Match Score", f"{result['final_score']}%")
                with c2:
                    st.metric("📄 JD Match",          f"{result['jd_score']}%")
                with c3:
                    st.metric("🏢 Company Fit",        f"{result['company_score']}%")

                # Score bar
                score = result["final_score"]
                st.progress(score / 100)
                if score >= 80:
                    st.success(f"🔥 Strong match for {company}!")
                elif score >= 60:
                    st.warning(f"📈 Decent match — a few gaps to fix.")
                elif score >= 40:
                    st.warning(f"⚠️ Moderate match — significant gaps exist.")
                else:
                    st.error(f"❌ Low match — this role needs skills you haven't listed.")

                st.divider()

                # ── Skill Breakdown ──
                col_a, col_b = st.columns(2)

                with col_a:
                    st.subheader("✅ Matched Skills")
                    if result["matched_skills"]:
                        for skill in result["matched_skills"]:
                            st.success(f"✔ {skill.title()}")
                    else:
                        st.info("No direct JD skill matches found.")

                with col_b:
                    st.subheader("❌ Missing from JD")
                    if result["missing_skills"]:
                        for skill in result["missing_skills"]:
                            st.error(f"✘ {skill.title()}")
                    else:
                        st.success("No missing skills — great coverage!")

                st.divider()

                # ── Company Must-Have ──
                if company != "General" and result["must_have_matched"] or result["must_have_missing"]:
                    st.subheader(f"🏢 {company} Must-Have Skills")
                    col_x, col_y = st.columns(2)
                    with col_x:
                        for s in result["must_have_matched"]:
                            st.success(f"✔ {s.title()}")
                    with col_y:
                        for s in result["must_have_missing"]:
                            st.error(f"✘ {s.title()} — CRITICAL MISSING")

                    if result["good_to_have_matched"]:
                        st.info(f"👍 Good-to-have skills you have: {', '.join(s.title() for s in result['good_to_have_matched'])}")

                    st.divider()

                # ── Recommendations ──
                st.subheader("💡 Recommendations")
                for rec in result["recommendations"]:
                    st.write(rec)

                # ── All Resume Skills ──
                with st.expander("📊 All Skills Detected in Your Resume"):
                    st.write(", ".join(s.title() for s in result["resume_skills"]) or "None detected")

                with st.expander("📋 All Skills Required in JD"):
                    st.write(", ".join(s.title() for s in result["jd_skills"]) or "None detected")
  
    # ========================= TAB 3 =========================
    with tab3:
        st.header("📈 Skill Gap Roadmap")

        selected_name = st.selectbox("Select Resume", list(resumes.keys()), key="roadmap")
        resume_text = resumes[selected_name]

        role = st.selectbox("🎯 Target Role", [
            "Software Engineer", "Web Developer", "Data Analyst",
            "AI Engineer", "Fullstack Developer", "Backend Developer",
            "Frontend Developer", "DevOps Engineer"
        ])

        if st.button("🗺️ Generate My Roadmap"):
            from resume_analyzer import analyze_resume

            with st.spinner("Analyzing your skills and building roadmap..."):
                result = analyze_resume(resume_text)

            resume_skills = [s.lower() for s in result["skills"]["all"]]

            # ── Role Requirements ──────────────────────────────────────────
            ROLE_REQUIREMENTS = {
                "Software Engineer": {
                    "must": ["python", "java", "data structures", "algorithms", "sql", "git"],
                    "good": ["system design", "docker", "aws", "spring boot", "oops"],
                },
                "Web Developer": {
                    "must": ["html", "css", "javascript", "react", "git"],
                    "good": ["typescript", "next.js", "tailwind css", "rest api", "figma"],
                },
                "Data Analyst": {
                    "must": ["python", "sql", "excel", "pandas", "numpy"],
                    "good": ["tableau", "power bi", "matplotlib", "seaborn", "statistics"],
                },
                "AI Engineer": {
                    "must": ["python", "machine learning", "deep learning", "nlp", "pandas"],
                    "good": ["tensorflow", "pytorch", "scikit-learn", "opencv", "huggingface"],
                },
                "Fullstack Developer": {
                    "must": ["html", "css", "javascript", "react", "node.js", "sql", "git"],
                    "good": ["typescript", "mongodb", "docker", "rest api", "aws"],
                },
                "Backend Developer": {
                    "must": ["python", "java", "sql", "rest api", "git"],
                    "good": ["docker", "aws", "mongodb", "redis", "system design"],
                },
                "Frontend Developer": {
                    "must": ["html", "css", "javascript", "react", "git"],
                    "good": ["typescript", "tailwind css", "next.js", "figma", "testing"],
                },
                "DevOps Engineer": {
                    "must": ["linux", "docker", "git", "aws", "ci/cd"],
                    "good": ["kubernetes", "terraform", "jenkins", "python", "shell scripting"],
                },
            }

            # ── Free Resources ─────────────────────────────────────────────
            RESOURCES = {
                "python":           {"yt": "https://youtube.com/watch?v=_uQrJ0TkZlc", "course": "https://www.freecodecamp.org/learn/scientific-computing-with-python/"},
                "java":             {"yt": "https://youtube.com/watch?v=eIrMbAQSU34", "course": "https://www.udemy.com/course/java-the-complete-java-developer-course/"},
                "data structures":  {"yt": "https://youtube.com/watch?v=RBSGKlAvoiM", "course": "https://www.coursera.org/specializations/data-structures-algorithms"},
                "algorithms":       {"yt": "https://youtube.com/watch?v=8hly31xKli0", "course": "https://leetcode.com/explore/"},
                "sql":              {"yt": "https://youtube.com/watch?v=HXV3zeQKqGY", "course": "https://www.w3schools.com/sql/"},
                "git":              {"yt": "https://youtube.com/watch?v=RGOj5yH7evk", "course": "https://learngitbranching.js.org/"},
                "html":             {"yt": "https://youtube.com/watch?v=pQN-pnXPaVg", "course": "https://www.freecodecamp.org/learn/responsive-web-design/"},
                "css":              {"yt": "https://youtube.com/watch?v=1Rs2ND1ryYc", "course": "https://www.freecodecamp.org/learn/responsive-web-design/"},
                "javascript":       {"yt": "https://youtube.com/watch?v=W6NZfCO5SIk", "course": "https://javascript.info/"},
                "react":            {"yt": "https://youtube.com/watch?v=bMknfKXIFA8", "course": "https://react.dev/learn"},
                "node.js":          {"yt": "https://youtube.com/watch?v=Oe421EPjeBE", "course": "https://www.freecodecamp.org/learn/back-end-development-and-apis/"},
                "machine learning": {"yt": "https://youtube.com/watch?v=NWONeJKn6kc", "course": "https://www.coursera.org/learn/machine-learning"},
                "deep learning":    {"yt": "https://youtube.com/watch?v=aircAruvnKk", "course": "https://www.deeplearning.ai/"},
                "docker":           {"yt": "https://youtube.com/watch?v=fqMOX6JJhGo", "course": "https://docs.docker.com/get-started/"},
                "aws":              {"yt": "https://youtube.com/watch?v=3hLmDS179YE", "course": "https://aws.amazon.com/training/"},
                "system design":    {"yt": "https://youtube.com/watch?v=i53Gi_K3o7I", "course": "https://github.com/donnemartin/system-design-primer"},
                "typescript":       {"yt": "https://youtube.com/watch?v=BwuLxPH8IDs", "course": "https://www.typescriptlang.org/docs/"},
                "pandas":           {"yt": "https://youtube.com/watch?v=vmEHCJofslg", "course": "https://pandas.pydata.org/docs/getting_started/"},
                "tensorflow":       {"yt": "https://youtube.com/watch?v=tPYj3fFJGjk", "course": "https://www.tensorflow.org/tutorials"},
                "pytorch":          {"yt": "https://youtube.com/watch?v=c36lUUr864M", "course": "https://pytorch.org/tutorials/"},
                "kubernetes":       {"yt": "https://youtube.com/watch?v=X48VuDVv0do", "course": "https://kubernetes.io/docs/tutorials/"},
                "linux":            {"yt": "https://youtube.com/watch?v=sWbUDq4S6Y8", "course": "https://linuxjourney.com/"},
                "mongodb":          {"yt": "https://youtube.com/watch?v=-56x56UppqQ", "course": "https://learn.mongodb.com/"},
                "tableau":          {"yt": "https://youtube.com/watch?v=TPMlZxRRaBQ", "course": "https://www.tableau.com/learn/training"},
                "excel":            {"yt": "https://youtube.com/watch?v=Vl0H-qTclOg", "course": "https://support.microsoft.com/en-us/excel"},
                "nlp":              {"yt": "https://youtube.com/watch?v=8rXD5-xhemo", "course": "https://huggingface.co/learn/nlp-course/"},
                "ci/cd":            {"yt": "https://youtube.com/watch?v=scEDHsr3APg", "course": "https://docs.github.com/en/actions"},
                "shell scripting":  {"yt": "https://youtube.com/watch?v=v-F3YLd6oMw", "course": "https://www.shellscript.sh/"},
                "figma":            {"yt": "https://youtube.com/watch?v=FTFaQWZBqQ8", "course": "https://www.figma.com/resources/learn-design/"},
                "next.js":          {"yt": "https://youtube.com/watch?v=mTz0GXj8NN0", "course": "https://nextjs.org/learn"},
                "oops":             {"yt": "https://youtube.com/watch?v=SiBw7os-_zI", "course": "https://www.geeksforgeeks.org/object-oriented-programming-oops-concept-in-java/"},
            }

            req = ROLE_REQUIREMENTS.get(role, ROLE_REQUIREMENTS["Software Engineer"])
            must_have  = req["must"]
            good_have  = req["good"]

            have_must    = [s for s in must_have if s in resume_skills]
            missing_must = [s for s in must_have if s not in resume_skills]
            have_good    = [s for s in good_have if s in resume_skills]
            missing_good = [s for s in good_have if s not in resume_skills]

            # ── Section 1: Skill Comparison ────────────────────────────────
            st.subheader("1️⃣ Resume Skills vs Role Requirements")

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**✅ Must-Have Skills You Have**")
                if have_must:
                    for s in have_must:
                        st.success(f"✔ {s.title()}")
                else:
                    st.warning("None of the must-have skills found!")

                st.markdown("**👍 Good-to-Have Skills You Have**")
                if have_good:
                    for s in have_good:
                        st.info(f"✔ {s.title()}")
                else:
                    st.info("None yet — these are bonus skills.")

            with col_b:
                st.markdown("**🚨 Must-Have Skills MISSING**")
                if missing_must:
                    for s in missing_must:
                        st.error(f"✘ {s.title()}")
                else:
                    st.success("You have all must-have skills! 🎉")

                st.markdown("**📌 Good-to-Have Skills MISSING**")
                if missing_good:
                    for s in missing_good:
                        st.warning(f"✘ {s.title()}")
                else:
                    st.success("Great coverage on bonus skills too!")

            # Readiness score
            readiness = int(((len(have_must) / len(must_have)) * 70) +
                            ((len(have_good) / len(good_have)) * 30)) if must_have and good_have else 0
            st.divider()
            st.subheader(f"🎯 Role Readiness: {readiness}%")
            st.progress(readiness / 100)
            if readiness >= 80:
                st.success("You're well prepared for this role!")
            elif readiness >= 50:
                st.warning("Good base — fill the gaps and you're ready.")
            else:
                st.error("Significant skill gaps — follow the roadmap below.")

            st.divider()

            # ── Section 2: Week-by-Week Plan ───────────────────────────────
            st.subheader("2️⃣ Week-by-Week Learning Plan")

            all_missing = missing_must + missing_good
            week = 1

            if not all_missing:
                st.success("🎉 No skill gaps! Focus on building projects and practicing interviews.")
            else:
                for i in range(0, len(all_missing), 2):
                    batch = all_missing[i:i+2]
                    with st.expander(f"📅 Week {week}–{week+1}: {' + '.join(s.title() for s in batch)}"):
                        for skill in batch:
                            st.markdown(f"**🎯 {skill.title()}**")
                            st.write(f"→ Spend 1–2 hours daily on this skill.")
                            st.write(f"→ Goal: Build one small project or complete one exercise using {skill.title()}.")

                            res = RESOURCES.get(skill.lower())
                            if res:
                                st.markdown(f"📺 [Watch on YouTube]({res['yt']})  |  📚 [Free Course]({res['course']})")
                            else:
                                st.markdown(f"📺 Search '{skill} tutorial' on YouTube  |  📚 Check GeeksforGeeks or freeCodeCamp")
                            st.write("")
                    week += 2

                # Final weeks — projects + interviews
                with st.expander(f"📅 Week {week}–{week+2}: Build Projects + Interview Prep"):
                    st.write("→ Build 1 project combining all the skills you just learned.")
                    st.write("→ Push it to GitHub with a proper README.")
                    st.write("→ Practice 2–3 LeetCode problems daily.")
                    st.write("→ Do 2 mock interviews using our Interview System.")
                    st.markdown("📺 [System Design Basics](https://youtube.com/watch?v=i53Gi_K3o7I)  |  📚 [LeetCode](https://leetcode.com)")

            st.divider()

            # ── Section 3: Resources Summary ───────────────────────────────
            st.subheader("3️⃣ Free Learning Resources")

            if missing_must:
                st.markdown("**🚨 Priority Resources (Must-Have Gaps)**")
                for skill in missing_must:
                    res = RESOURCES.get(skill.lower())
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col1:
                        st.write(f"🔴 **{skill.title()}**")
                    with col2:
                        if res:
                            st.markdown(f"[▶ YouTube]({res['yt']})")
                        else:
                            st.write("Search on YouTube")
                    with col3:
                        if res:
                            st.markdown(f"[📚 Course]({res['course']})")
                        else:
                            st.write("freeCodeCamp")

            if missing_good:
                st.markdown("**📌 Bonus Resources (Good-to-Have)**")
                for skill in missing_good:
                    res = RESOURCES.get(skill.lower())
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col1:
                        st.write(f"🟡 **{skill.title()}**")
                    with col2:
                        if res:
                            st.markdown(f"[▶ YouTube]({res['yt']})")
                        else:
                            st.write("Search on YouTube")
                    with col3:
                        if res:
                            st.markdown(f"[📚 Course]({res['course']})")
                        else:
                            st.write("freeCodeCamp")                  

    # ========================= TAB 4 =========================
    with tab4:
        st.header("✍️ Resume Improver")

        selected_name = st.selectbox("Select Resume", list(resumes.keys()), key="improver")
        resume_text = resumes[selected_name]

        if st.button("🚀 Improve My Resume"):
            import re
            from resume_analyzer import analyze_resume

            with st.spinner("Analyzing and improving your resume..."):
                result = analyze_resume(resume_text)

            text = resume_text
            text_lower = text.lower()

            # ══════════════════════════════════════════════════
            # 1. MISSING SECTIONS
            # ══════════════════════════════════════════════════
            st.subheader("1️⃣ Missing Sections")

            SECTIONS = {
                "Experience / Internship": ["experience", "internship", "work experience", "employment"],
                "Projects":               ["project", "built", "developed", "created"],
                "Skills":                 ["skills", "technical skills", "technologies"],
                "Education":              ["education", "bachelor", "b.e", "b.tech", "degree", "cgpa"],
                "Certifications":         ["certification", "certified", "badge", "certificate"],
                "Summary / Objective":    ["objective", "summary", "career objective", "about me"],
                "Achievements / Awards":  ["achievement", "award", "winner", "rank", "honor", "activities", "activity"],
                "GitHub / LinkedIn":      None,
                "Contact Info":           None,
            }

            missing_sections = []
            present_sections = []
            lines = [line.strip().lower() for line in text.split("\n")]

            def is_heading(line, keywords):
                line = line.strip("•-– \t")
                for kw in keywords:
                    if kw in line and len(line.split()) <= 5:
                        return True
                return False

            for section, keywords in SECTIONS.items():
                if section == "GitHub / LinkedIn":
                    found = "github" in text_lower and "linkedin" in text_lower
                elif section == "Contact Info":
                    found = bool(re.search(r'@|\+91|phone|mail|email', text_lower))
                else:
                    found = any(is_heading(line, keywords) for line in lines)

                if found:
                    present_sections.append(section)
                else:
                    missing_sections.append(section)

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**✅ Sections Present**")
                for s in present_sections:
                    st.success(f"✔ {s}")
            with col_b:
                st.markdown("**❌ Missing Sections**")
                if missing_sections:
                    for s in missing_sections:
                        st.error(f"✘ {s}")
                    st.warning("Add these sections to significantly improve your resume score.")
                else:
                    st.success("All major sections are present! 🎉")

            st.divider()

            # ══════════════════════════════════════════════════
            # 2. BULLET POINT REWRITER
            # ══════════════════════════════════════════════════
            st.subheader("2️⃣ Bullet Point Rewriter")
            st.caption("Weak action verbs replaced with strong ones + improvements shown")

            WEAK_TO_STRONG = {
                "worked on":      "Developed",
                "was responsible for": "Led",
                "helped with":    "Assisted in building",
                "did":            "Executed",
                "made":           "Engineered",
                "tried to":       "Successfully implemented",
                "was part of":    "Contributed to",
                "used":           "Leveraged",
                "handled":        "Managed",
                "looked at":      "Analyzed",
                "fixed":          "Resolved",
                "wrote":          "Authored",
                "worked with":    "Collaborated with",
                "set up":         "Configured and deployed",
                "built":          "Architected and built",
                "tested":         "Validated and tested",
                "created":        "Designed and developed",
                "helped":         "Facilitated",
                "showed":         "Demonstrated",
                "learned":        "Acquired proficiency in",
            }

            improved_text = text
            changes_made = []

            for weak, strong in WEAK_TO_STRONG.items():
                pattern = re.compile(r'\b' + re.escape(weak) + r'\b', re.IGNORECASE)
                if pattern.search(improved_text):
                    improved_text = pattern.sub(strong, improved_text)
                    changes_made.append((weak, strong))

            if changes_made:
                st.markdown("**Changes made:**")
                for weak, strong in changes_made:
                    st.markdown(f"❌ ~~{weak}~~ → ✅ **{strong}**")
            else:
                st.info("No weak action verbs detected — your language is already strong!")

            st.divider()

            # ══════════════════════════════════════════════════
            # 3. BEFORE vs AFTER
            # ══════════════════════════════════════════════════
            st.subheader("3️⃣ Before vs After Comparison")

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**📄 Original Resume**")
                st.text_area("", value=resume_text, height=300, key="before", disabled=True)
            with col2:
                st.markdown("**✨ Improved Resume**")
                st.text_area("", value=improved_text, height=300, key="after", disabled=True)

            st.divider()

            # ══════════════════════════════════════════════════
            # 4. QUICK WINS SUMMARY
            # ══════════════════════════════════════════════════
            st.subheader("4️⃣ Quick Wins — Do These First")

            quick_wins = []

            if missing_sections:
                quick_wins.append(f"➕ Add missing sections: {', '.join(missing_sections[:3])}")
            if changes_made:
                quick_wins.append(f"✏️ Replace {len(changes_made)} weak action verb(s) already shown above")
            if not any(char.isdigit() for char in resume_text):
                quick_wins.append("📊 Add numbers/metrics to at least 3 project bullet points")
            if "github" not in text_lower:
                quick_wins.append("🔗 Add your GitHub profile link")
            if "linkedin" not in text_lower:
                quick_wins.append("🔗 Add your LinkedIn profile link")
            if len(resume_text.split()) < 300:
                quick_wins.append("📝 Resume is too short — add more detail to projects and skills")
            if len(resume_text.split()) > 800:
                quick_wins.append("✂️ Resume may be too long — keep it to 1 page for freshers")

            if quick_wins:
                for qw in quick_wins:
                    st.warning(qw)
            else:
                st.success("🏆 Resume is in great shape! Focus on tailoring it per job application.")
# =========================================================
# RECRUITER DASHBOARD ONLY
# =========================================================
elif user_role == "Recruiter":

    st.header("🧑‍💼 Recruiter Dashboard")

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
