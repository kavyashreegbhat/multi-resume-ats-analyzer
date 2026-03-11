def analyze_resume(resume_text):
    text = resume_text.lower()

    # ─── SKILL DETECTION ───────────────────────────────────────────
    skill_map = {
        # Languages
        "Python": "python", "Java": "java", "C++": "c++",
        "C": [" c ", "\nc\n", "c,", ",c "], "JavaScript": "javascript",
        "TypeScript": "typescript", "SQL": "sql", "Kotlin": "kotlin",
        "Go": [" go ", "golang"], "Rust": "rust", "R": [" r ", "r programming"],

        # Web
        "React": "react", "HTML": "html", "CSS": "css",
        "Node.js": "node.js", "Express": "express", "Django": "django",
        "Flask": "flask", "Spring Boot": "spring boot", "Next.js": "next.js",
        "Vue.js": "vue", "Angular": "angular", "Tailwind CSS": "tailwind",
        "Bootstrap": "bootstrap", "REST API": ["rest api", "restful"],
        "GraphQL": "graphql",

        # Data / AI / ML
        "Machine Learning": "machine learning", "Deep Learning": "deep learning",
        "TensorFlow": "tensorflow", "PyTorch": "pytorch",
        "Scikit-learn": "scikit", "NLP": ["nlp", "natural language"],
        "Pandas": "pandas", "NumPy": "numpy", "Matplotlib": "matplotlib",
        "Seaborn": "seaborn", "OpenCV": "opencv",
        "Generative AI": "generative ai", "LLM": ["llm", "large language"],
        "Speech Recognition": "speech", "Computer Vision": "computer vision",

        # Tools / Cloud
        "Git": "git", "GitHub": "github", "Docker": "docker",
        "Kubernetes": "kubernetes", "AWS": "aws", "GCP": ["gcp", "google cloud"],
        "Azure": "azure", "CI/CD": ["ci/cd", "github actions"],
        "Streamlit": "streamlit", "VS Code": "vs code",
        "Unix/Shell": ["unix", "shell scripting"],

        # Databases
        "PostgreSQL": "postgresql", "MySQL": "mysql",
        "MongoDB": "mongodb", "Supabase": "supabase",
        "Firebase": "firebase", "Redis": "redis",

        # Concepts
        "Data Structures": ["data structures", "dsa"],
        "Algorithms": "algorithms", "OOP": ["oop", "object oriented"],
        "DBMS": "dbms", "OS": "operating systems",
        "Computer Networks": "computer networks",
        "Software Engineering": "software engineering",
        "System Design": "system design",
    }

    detected = []
    for skill, pattern in skill_map.items():
        if isinstance(pattern, list):
            if any(p in text for p in pattern):
                detected.append(skill)
        else:
            if pattern in text:
                detected.append(skill)

    # ─── CATEGORY BUCKETS ──────────────────────────────────────────
    languages   = [s for s in detected if s in ["Python","Java","C++","C","JavaScript","TypeScript","SQL","Kotlin","Go","Rust","R"]]
    web         = [s for s in detected if s in ["React","HTML","CSS","Node.js","Express","Django","Flask","Spring Boot","Next.js","Vue.js","Angular","Tailwind CSS","Bootstrap","REST API","GraphQL"]]
    ai_ml       = [s for s in detected if s in ["Machine Learning","Deep Learning","TensorFlow","PyTorch","Scikit-learn","NLP","Pandas","NumPy","Matplotlib","Seaborn","OpenCV","Generative AI","LLM","Speech Recognition","Computer Vision"]]
    tools       = [s for s in detected if s in ["Git","GitHub","Docker","Kubernetes","AWS","GCP","Azure","CI/CD","Streamlit","VS Code","Unix/Shell"]]
    databases   = [s for s in detected if s in ["PostgreSQL","MySQL","MongoDB","Supabase","Firebase","Redis"]]
    concepts    = [s for s in detected if s in ["Data Structures","Algorithms","OOP","DBMS","OS","Computer Networks","Software Engineering","System Design"]]
    cloud       = [s for s in detected if s in ["AWS","GCP","Azure","Docker","Kubernetes","CI/CD"]]

    # ─── RESUME SIGNALS ────────────────────────────────────────────
    has_projects      = any(w in text for w in ["project","built","developed","implemented","created","designed"])
    has_experience    = any(w in text for w in ["internship","experience","worked at","employed","company","organization"])
    has_certifications= any(w in text for w in ["certification","certified","badge","course"])
    has_metrics       = any(w in text for w in ["%", "users", "reduced", "improved", "increased", "achieved", "deployed"])
    has_education     = any(w in text for w in ["bachelor","master","b.e","b.tech","degree","cgpa","gpa","university","college"])
    has_cgpa          = "cgpa" in text or "gpa" in text
    has_linkedin      = "linkedin" in text
    has_github        = "github" in text
    has_dsa           = any(w in text for w in ["data structures", "algorithms", "dsa", "leetcode"])
    has_cloud         = bool(cloud)
    has_ai            = bool(ai_ml)

    # extract cgpa value
    import re
    cgpa_match = re.search(r'cgpa[:\s]*([0-9.]+)', text)
    cgpa = float(cgpa_match.group(1)) if cgpa_match else None

    # count projects roughly
    project_count = len(re.findall(r'\n[A-Z][^\n]{5,60}\n', resume_text))

    # ─── ATS SCORE ─────────────────────────────────────────────────
    score = 0
    score += min(len(languages) * 5, 20)   # up to 20 pts
    score += min(len(web) * 4, 15)          # up to 15 pts
    score += min(len(ai_ml) * 4, 12)        # up to 12 pts
    score += min(len(tools) * 3, 10)        # up to 10 pts
    score += min(len(databases) * 3, 9)     # up to 9 pts
    score += 8 if has_projects else 0
    score += 5 if has_experience else 0
    score += 4 if has_certifications else 0
    score += 6 if has_metrics else 0
    score += 3 if has_linkedin and has_github else 0
    score += 3 if has_dsa else 0
    score += 5 if has_cloud else 0
    if cgpa and cgpa >= 9.0:
        score += 5
    elif cgpa and cgpa >= 8.0:
        score += 3
    score = min(score, 100)

    # ─── STRENGTHS ─────────────────────────────────────────────────
    strengths = []
    if len(languages) >= 3:
        strengths.append(f"Strong multi-language proficiency ({', '.join(languages[:4])}) — makes you versatile across roles.")
    if has_dsa:
        strengths.append("Explicit DSA focus is a major green flag for product companies and SDE roles.")
    if has_projects:
        strengths.append("Project experience demonstrates real-world application of skills beyond academics.")
    if has_ai:
        strengths.append(f"AI/ML exposure ({', '.join(ai_ml[:3])}) is a strong differentiator in the current job market.")
    if cgpa and cgpa >= 9.0:
        strengths.append(f"Outstanding CGPA of {cgpa} signals academic excellence to recruiters.")
    elif cgpa and cgpa >= 8.0:
        strengths.append(f"Good CGPA of {cgpa} is above the typical shortlisting threshold.")
    if has_certifications:
        strengths.append("Certifications show proactive learning beyond the classroom curriculum.")
    if has_linkedin and has_github:
        strengths.append("GitHub + LinkedIn presence improves recruiter findability and credibility.")
    if len(web) >= 4:
        strengths.append(f"Solid web stack ({', '.join(web[:4])}) qualifies you for frontend and fullstack roles.")
    if not strengths:
        strengths.append("Resume has foundational structure — needs more content to stand out.")

    # ─── MISSING SKILLS ────────────────────────────────────────────
    missing = []
    if not has_cloud:
        missing.append(("Cloud Platform (AWS/GCP/Azure)", "Cloud skills are now expected even for entry-level roles. Even a free-tier project on AWS or GCP helps."))
    if not any(s in detected for s in ["Docker", "Kubernetes"]):
        missing.append(("Docker / Containerization", "Containerization knowledge is increasingly expected. Learn Docker basics and deploy a project with it."))
    if not any(s in detected for s in ["TensorFlow", "PyTorch", "Scikit-learn"]) and has_ai:
        missing.append(("ML Libraries (TensorFlow / PyTorch / Scikit-learn)", "You mention AI projects but no specific ML frameworks are listed — add whichever you used."))
    if not any(s in detected for s in ["Django", "Flask", "Spring Boot", "Node.js", "Express"]):
        missing.append(("Backend Framework (Flask / Django / Spring Boot)", "A dedicated backend framework strengthens your full-stack and backend intern applications significantly."))
    if not any(s in detected for s in ["PostgreSQL", "MySQL", "MongoDB"]):
        missing.append(("Specific Database (PostgreSQL / MySQL / MongoDB)", "Listing SQL alone isn't enough — mention the actual database systems you've worked with."))
    if not has_metrics:
        missing.append(("Quantified Achievements", "None of your project bullets have numbers/metrics. Even estimated figures (e.g. '500+ records', 'reduced load time by 40%') boost ATS and recruiter scores."))
    if not has_experience:
        missing.append(("Work Experience / Internship", "No experience section detected. Even a 1-month internship or freelance project here adds significant weight."))
    if not any(s in detected for s in ["CI/CD", "GitHub Actions"]):
        missing.append(("CI/CD / GitHub Actions", "Basic CI/CD knowledge sets you apart from peers. Try automating deployment of one project."))

    # ─── ATS TIPS ──────────────────────────────────────────────────
    ats_tips = [
        "Add specific database names (PostgreSQL, MySQL, MongoDB) instead of just 'SQL'.",
        "List TypeScript, Tailwind CSS, Supabase explicitly in your Skills section — they appear in projects but not skills.",
        "Quantify every project bullet: users served, files processed, time saved, accuracy achieved.",
        "Tailor your Career Objective for each application — include the exact role title and company name.",
        "Add 'RESTful APIs', 'OOP', 'Agile' as keywords if applicable — these are common ATS filters.",
        "Consider renaming 'Core Strengths' to 'Key Skills' or just merge into Technical Skills for better ATS parsing.",
        "Spell out acronyms once: e.g. 'Natural Language Processing (NLP)' instead of just NLP.",
    ]
    if not has_cloud:
        ats_tips.append("Add any cloud exposure (even GCP from your Vertex AI certification) to a Cloud section.")
    if not has_metrics:
        ats_tips.append("ATS systems increasingly weight impact-oriented language — add numbers to every project.")

    # ─── PROJECT SUGGESTIONS ───────────────────────────────────────
    project_suggestions = []
    if not has_cloud:
        project_suggestions.append({
            "title": "Cloud-Deployed Full-Stack App",
            "desc": "Deploy one of your existing projects (e.g. Medinexus) to AWS/GCP using Docker + GitHub Actions CI/CD. This alone fills 3 missing skill gaps in one project."
        })
    if has_ai:
        project_suggestions.append({
            "title": "Advanced NLP Project",
            "desc": "Build a text summarizer or sentiment analyzer using HuggingFace Transformers (PyTorch). This adds TensorFlow/PyTorch to your resume with real project evidence."
        })
    project_suggestions.append({
        "title": "REST API Backend with Spring Boot or Flask",
        "desc": "Build a standalone REST API (e.g. for your ATS Analyzer) using Spring Boot (Java) or Flask (Python). Add JWT auth, PostgreSQL, and Swagger docs."
    })
    project_suggestions.append({
        "title": "ETL Data Pipeline",
        "desc": "Extract data from a public API, transform it with Pandas, and load into PostgreSQL. Adds data engineering keywords and shows backend data skills."
    })

    # ─── JOB ROLES ─────────────────────────────────────────────────
    roles = []
    if has_dsa and len(languages) >= 2:
        roles.append(("SDE Intern / Software Engineer Intern", "High fit — strong DSA + multi-language proficiency."))
    if has_ai:
        roles.append(("AI/ML Engineer Intern", "Strong fit — multiple AI projects and Generative AI exposure."))
    if len(web) >= 4:
        roles.append(("Frontend Developer Intern", "Very strong — React, TypeScript, Tailwind CSS, UI/UX all listed."))
    if len(web) >= 3 and databases:
        roles.append(("Full-Stack Developer Intern", "Good fit — Medinexus shows end-to-end full-stack capability."))
    if has_ai and "Streamlit" in detected:
        roles.append(("Data Science / ML Intern", "ATS Analyzer project directly demonstrates data science workflow."))
    if not roles:
        roles.append(("Software Engineer Intern", "General fit based on technical skills detected."))

    # ─── JOB MATCH % ───────────────────────────────────────────────
    match_score = 0
    match_score += 20 if has_dsa else 0
    match_score += 15 if len(languages) >= 3 else (8 if len(languages) >= 1 else 0)
    match_score += 15 if has_projects else 0
    match_score += 10 if has_ai else 0
    match_score += 10 if len(web) >= 3 else (5 if len(web) >= 1 else 0)
    match_score += 10 if has_certifications else 0
    match_score += 5 if has_metrics else 0
    match_score += 5 if has_education else 0
    match_score += 5 if has_experience else 0
    match_score += 5 if has_cloud else 0
    match_score = min(match_score, 100)

    # ─── SKILL ROADMAP ─────────────────────────────────────────────
    roadmap = {
        "Short-Term (0–3 months)": [],
        "Mid-Term (3–6 months)": [],
        "Long-Term (6–12 months)": []
    }

    if not has_cloud:
        roadmap["Short-Term (0–3 months)"].append("Complete GCP / AWS free-tier fundamentals course and deploy one project to cloud.")
    if not any(s in detected for s in ["TensorFlow","PyTorch","Scikit-learn"]):
        roadmap["Short-Term (0–3 months)"].append("Add Scikit-learn or PyTorch — implement one ML model with it (start with classification/regression).")
    if not any(s in detected for s in ["Flask","Django","Spring Boot"]):
        roadmap["Short-Term (0–3 months)"].append("Build a REST API using Flask (Python) or Spring Boot (Java) — deploy it with basic auth and a database.")
    roadmap["Short-Term (0–3 months)"].append("Quantify all existing project bullets with estimated metrics before applying anywhere.")

    roadmap["Mid-Term (3–6 months)"].append("Learn Docker basics — containerize one of your existing projects.")
    roadmap["Mid-Term (3–6 months)"].append("Set up GitHub Actions CI/CD pipeline for automatic deploy on push.")
    roadmap["Mid-Term (3–6 months)"].append("Practice 2–3 LeetCode problems daily — aim for 100+ Medium problems solved.")
    if has_ai:
        roadmap["Mid-Term (3–6 months)"].append("Explore HuggingFace Transformers — fine-tune a small model on a custom dataset.")

    roadmap["Long-Term (6–12 months)"].append("Study System Design fundamentals — read 'Designing Data-Intensive Applications' or watch Gaurav Sen's YouTube series.")
    roadmap["Long-Term (6–12 months)"].append("Contribute to an open-source project on GitHub — even documentation or bug fixes count.")
    roadmap["Long-Term (6–12 months)"].append("Aim for AWS Cloud Practitioner or GCP Associate Cloud Engineer certification.")
    if not has_experience:
        roadmap["Long-Term (6–12 months)"].append("Actively apply for internships — target startups on AngelList/LinkedIn alongside FAANG.")

    return {
        "skills": {
            "languages": languages,
            "web": web,
            "ai_ml": ai_ml,
            "tools": tools,
            "databases": databases,
            "concepts": concepts,
            "all": detected
        },
        "ats_score": score,
        "strengths": strengths,
        "missing": missing,
        "ats_tips": ats_tips,
        "project_suggestions": project_suggestions,
        "roles": roles,
        "match_score": match_score,
        "roadmap": roadmap,
    }
