import re

# keyword-based ATS scoring
def keyword_score(resume_text, jd_text=None):
    resume_words = set(resume_text.lower().split())

    if jd_text:
        jd_words = set(jd_text.lower().split())
    else:
        jd_words = {
            "python","java","sql","ml","ai","data","react",
            "node","aws","docker","git","api","nlp","tensorflow"
        }

    matched = resume_words.intersection(jd_words)
    score = int((len(matched) / len(jd_words)) * 100)

    return score, list(matched)


# formatting score
def formatting_score(resume_text):
    sections = ["education", "experience", "skills", "projects"]
    found = sum(1 for sec in sections if sec in resume_text.lower())
    return int((found / len(sections)) * 100)


# recruiter weight system
def recruiter_weight(resume_text):
    score = 0

    if "intern" in resume_text.lower():
        score += 20
    if "project" in resume_text.lower():
        score += 20
    if "certification" in resume_text.lower():
        score += 15
    if "lead" in resume_text.lower():
        score += 15

    return min(score, 100)


# final ATS hybrid score
def final_ats_score(resume_text, jd_text=None):
    kw_score, matched = keyword_score(resume_text, jd_text)
    fmt_score = formatting_score(resume_text)
    rec_score = recruiter_weight(resume_text)

    final = int((kw_score * 0.5) + (fmt_score * 0.3) + (rec_score * 0.2))

    return {
        "final_score": final,
        "keyword_score": kw_score,
        "formatting_score": fmt_score,
        "recruiter_weight": rec_score,
        "matched_keywords": matched
    }
