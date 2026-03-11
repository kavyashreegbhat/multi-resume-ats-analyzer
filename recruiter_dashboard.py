def rank_candidates(resumes):

    ranked = []

    for name, text in resumes.items():

        score = 0

        if "python" in text.lower():
            score += 20
        if "ml" in text.lower():
            score += 20
        if "intern" in text.lower():
            score += 20
        if "project" in text.lower():
            score += 20

        ranked.append((name, score))

    ranked.sort(key=lambda x: x[1], reverse=True)

    return ranked
