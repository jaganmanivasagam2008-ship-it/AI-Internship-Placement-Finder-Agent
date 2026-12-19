"""Transparent, rule-based matching (not an external AI service)."""

import re


def normalize_skills(value):
    return {
        skill.strip().casefold()
        for skill in re.split(r"[,;\n]", value or "")
        if skill.strip()
    }


def score_opportunity(student, opportunity):
    student_skills = normalize_skills(student["skills"])
    required_skills = normalize_skills(opportunity["required_skills"])
    skill_labels = {
        skill.strip().casefold(): skill.strip()
        for skill in re.split(r"[,;\n]", opportunity["required_skills"] or "")
        if skill.strip()
    }
    matched = sorted(
        (skill_labels[skill] for skill in student_skills & required_skills),
        key=str.casefold,
    )
    missing = sorted(
        (skill_labels[skill] for skill in required_skills - student_skills),
        key=str.casefold,
    )

    skill_score = len(matched) / len(required_skills) if required_skills else 0
    score = skill_score * 70
    reasons = []
    if matched:
        reasons.append("Your " + ", ".join(matched) + " skills match this opportunity.")
    elif required_skills:
        reasons.append("This opportunity may help you build relevant skills.")

    preferred_role = (student["preferred_role"] or "").casefold().strip()
    title = opportunity["title"].casefold()
    if preferred_role and (preferred_role in title or title in preferred_role):
        score += 15
        reasons.append("The role aligns with your preferred job role.")

    preferred_location = (student["preferred_location"] or "").casefold().strip()
    location = opportunity["location"].casefold()
    if preferred_location and (preferred_location in location or location in preferred_location):
        score += 10
        reasons.append("The location matches your preference.")
    elif preferred_location and location == "remote":
        score += 5
        reasons.append("This remote opportunity is accessible from your preferred location.")

    preferred_type = student["preferred_type"]
    if preferred_type == "Both" or preferred_type == opportunity["opportunity_type"]:
        score += 5
    else:
        score -= 10

    if missing:
        reasons.append(
            "Learning " + ", ".join(sorted(missing)) + " could improve your suitability."
        )
    return {
        "match_score": max(0, min(100, round(score))),
        "match_reason": " ".join(reasons) or "This opportunity is available to explore.",
        "matched_skills": matched,
        "missing_skills": missing,
    }


def rank_opportunities(student, opportunities):
    ranked = []
    for opportunity in opportunities:
        result = score_opportunity(student, opportunity)
        ranked.append({**dict(opportunity), **result})
    return sorted(ranked, key=lambda item: (-item["match_score"], item["deadline"]))
