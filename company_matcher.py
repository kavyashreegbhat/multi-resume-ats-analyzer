import re

# ── Skill Database ────────────────────────────────────────────────────────────
SKILLS_DB = [
    # Languages
    "python", "java", "c++", "c#", "javascript", "typescript", "kotlin",
    "swift", "go", "rust", "r", "scala", "php", "ruby",

    # Web
    "html", "css", "react", "angular", "vue", "node.js", "express",
    "django", "flask", "spring boot", "next.js", "tailwind", "bootstrap",
    "rest api", "graphql", "jquery",

    # Data / AI / ML
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
    "matplotlib", "seaborn", "keras", "opencv", "huggingface",
    "data analysis", "data science", "statistics", "tableau",
    "power bi", "excel", "spark", "hadoop", "airflow",

    # Databases
    "sql", "mysql", "postgresql", "mongodb", "redis", "firebase",
    "supabase", "oracle", "sqlite", "dynamodb",

    # Cloud / DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes",
    "ci/cd", "github actions", "jenkins", "terraform", "linux",
    "unix", "shell scripting",

    # Tools
    "git", "github", "jira", "figma", "postman", "vs code",
    "streamlit", "jupyter",

    # Core CS
    "data structures", "algorithms", "dsa", "system design",
    "object oriented", "oops", "design patterns", "microservices",
    "agile", "scrum", "testing", "unit testing",
]

# ── Company-specific required skills ─────────────────────────────────────────
COMPANY_PROFILES = {
    "Google": {
        "must_have": ["data structures", "algorithms", "python", "system design"],
        "good_to_have": ["machine learning", "distributed systems", "c++", "go"],
        "weight": 1.3
    },
    "Amazon": {
        "must_have": ["data structures", "algorithms", "java", "system design"],
        "good_to_have": ["aws", "microservices", "sql", "python"],
        "weight": 1.3
    },
    "TCS": {
        "must_have": ["java", "sql", "python"],
        "good_to_have": ["testing", "agile", "html", "css"],
        "weight": 1.0
    },
    "Infosys": {
        "must_have": ["java", "sql", "python"],
        "good_to_have": ["agile", "scrum", "testing", "javascript"],
        "weight": 1.0
    },
    "Startup": {
        "must_have": ["javascript", "python", "react"],
        "good_to_have": ["docker", "aws", "mongodb", "node.js"],
        "weight": 1.1
    },
    "Microsoft": {
        "must_have": ["data structures", "algorithms", "c#", "azure"],
        "good_to_have": ["system design", "python", "sql", "microservices"],
        "weight": 1.3
    },
    "Wipro": {
        "must_have": ["java", "sql", "python"],
        "good_to_have": ["testing", "html", "css", "agile"],
        "weight": 1.0
    },
    "Flipkart": {
        "must_have": ["data structures", "algorithms", "java", "python"],
        "good_to_have": ["system design", "sql", "microservices", "kafka"],
        "weight": 1.2
    },
}


def extract_skills_from_text(text: str) -> list:
    """Extract all known skills from a block of text."""
    text_lower = text.lower()
    found = []
    for skill in SKILLS_DB:
        # Use word boundary matching for short skills to avoid false matches
        if len(skill) <= 3:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found.append(skill)
        else:
            if skill in text_lower:
                found.append(skill)
    return list(set(found))


def company_match(resume_text: str, jd_text: str, company: str = "General") -> dict:
    """
    Full JD + Company matcher.

    Returns a detailed dict with:
    - match_score (0-100)
    - matched_skills
    - missing_skills
    - company_must_have status
    - recommendations
    """
    resume_skills = extract_skills_from_text(resume_text)
    jd_skills     = extract_skills_from_text(jd_text) if jd_text.strip() else []

    # ── JD Match ─────────────────────────────────────────────────────────────
    if jd_skills:
        matched_from_jd = [s for s in jd_skills if s in resume_skills]
        missing_from_jd = [s for s in jd_skills if s not in resume_skills]
        jd_score = int((len(matched_from_jd) / len(jd_skills)) * 100)
    else:
        matched_from_jd = []
        missing_from_jd = []
        jd_score = 0

    # ── Company Profile Match ─────────────────────────────────────────────────
    profile = COMPANY_PROFILES.get(company, None)
    company_score = 0
    must_have_matched = []
    must_have_missing = []
    good_to_have_matched = []

    if profile:
        must_have_matched = [s for s in profile["must_have"] if s in resume_skills]
        must_have_missing = [s for s in profile["must_have"] if s not in resume_skills]
        good_to_have_matched = [s for s in profile["good_to_have"] if s in resume_skills]

        must_score = int((len(must_have_matched) / len(profile["must_have"])) * 60)
        good_score = int((len(good_to_have_matched) / len(profile["good_to_have"])) * 40)
        company_score = int((must_score + good_score) * profile["weight"])
        company_score = min(company_score, 100)

    # ── Final Blended Score ───────────────────────────────────────────────────
    if jd_skills and profile:
        final_score = int((jd_score * 0.6) + (company_score * 0.4))
    elif jd_skills:
        final_score = jd_score
    elif profile:
        final_score = company_score
    else:
        final_score = 0

    # ── Recommendations ───────────────────────────────────────────────────────
    recommendations = []

    if must_have_missing:
        recommendations.append(f"🚨 Critical: Add {', '.join(must_have_missing)} — these are must-haves for {company}.")

    if missing_from_jd:
        top_missing = missing_from_jd[:4]
        recommendations.append(f"📌 JD requires: {', '.join(top_missing)} — not found in your resume.")

    if final_score >= 80:
        recommendations.append("✅ Strong match! Tailor your summary to mirror the JD language.")
    elif final_score >= 60:
        recommendations.append("📈 Good match. Fill skill gaps and quantify your project bullets.")
    elif final_score >= 40:
        recommendations.append("⚠️ Moderate match. Upskill in the missing areas before applying.")
    else:
        recommendations.append("❌ Low match. This JD requires significant skills you haven't listed.")

    return {
        "final_score": final_score,
        "jd_score": jd_score,
        "company_score": company_score,
        "matched_skills": matched_from_jd,
        "missing_skills": missing_from_jd,
        "must_have_matched": must_have_matched,
        "must_have_missing": must_have_missing,
        "good_to_have_matched": good_to_have_matched,
        "resume_skills": resume_skills,
        "jd_skills": jd_skills,
        "recommendations": recommendations,
    }