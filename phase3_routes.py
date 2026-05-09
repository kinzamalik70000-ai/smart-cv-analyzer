from flask import Flask, request, jsonify
from flask_cors import CORS
import re
import json
import os
import uuid
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ═══════════════════════════════════════════════════════════════════════════════
# FEATURE 1: AI CV SUGGESTIONS (rule-based rewriter)
# ═══════════════════════════════════════════════════════════════════════════════

WEAK_VERBS = {
    "worked on":    "developed",
    "helped with":  "collaborated on",
    "was responsible for": "managed",
    "did":          "executed",
    "made":         "built",
    "used":         "leveraged",
    "handled":      "coordinated",
    "looked at":    "analyzed",
    "worked with":  "partnered with",
    "tried to":     "successfully",
    "did some":     "performed",
    "assisted in":  "contributed to",
}

POWER_VERBS = [
    "Architected","Automated","Accelerated","Built","Championed","Collaborated",
    "Designed","Delivered","Developed","Drove","Enhanced","Engineered",
    "Executed","Founded","Generated","Implemented","Improved","Increased",
    "Launched","Led","Managed","Optimized","Orchestrated","Pioneered",
    "Reduced","Spearheaded","Streamlined","Transformed",
]

SECTION_TEMPLATES = {
    "summary": (
        "Results-driven {role} with {exp} years of experience in {skills}. "
        "Proven track record of delivering scalable solutions and collaborating "
        "with cross-functional teams. Passionate about {domain} and continuous learning."
    ),
}

REWRITE_TIPS = [
    {"issue": "No quantifiable metrics", "pattern": r'\b(improved|increased|reduced|optimized)\b(?!.*\d)',
     "fix": "Add specific numbers: 'Improved performance by 40%' instead of just 'Improved performance'"},
    {"issue": "Passive language detected", "pattern": r'\b(was responsible for|was involved in|helped to)\b',
     "fix": "Use active voice: 'Led X' instead of 'Was responsible for X'"},
    {"issue": "Vague skill listing", "pattern": r'(familiar with|knowledge of|exposure to)',
     "fix": "Be specific: 'Proficient in Python' or 'Built 3 projects using React'"},
    {"issue": "Missing impact statement", "pattern": r'\b(created|built|developed)\b(?!.*\b(result|impact|improved|increased|reduced|saving|enabling)\b)',
     "fix": "Add outcomes: 'Built X which resulted in Y'"},
    {"issue": "Weak opening words", "pattern": r'^(did|made|helped|tried)',
     "fix": "Start bullets with strong action verbs: 'Engineered', 'Designed', 'Launched'"},
]

def analyze_cv_for_suggestions(cv_text: str) -> dict:
    lines = cv_text.split('\n')
    suggestions = []
    rewritten_lines = []
    issues_found = []

    for line in lines:
        new_line = line
        # Replace weak verbs
        for weak, strong in WEAK_VERBS.items():
            if weak in line.lower():
                new_line = re.sub(re.escape(weak), strong, new_line, flags=re.IGNORECASE)
                issues_found.append(f"'{weak}' → '{strong}'")
        rewritten_lines.append(new_line)

    # Check for rewrite tips
    full_lower = cv_text.lower()
    for tip in REWRITE_TIPS:
        if re.search(tip["pattern"], full_lower):
            suggestions.append({"issue": tip["issue"], "fix": tip["fix"]})

    # Check for missing sections
    missing_sections = []
    for sec in ["summary", "skills", "experience", "projects", "education"]:
        if sec not in full_lower:
            missing_sections.append(sec.title())

    if missing_sections:
        suggestions.append({
            "issue": f"Missing sections: {', '.join(missing_sections)}",
            "fix": f"Add these sections to improve ATS score: {', '.join(missing_sections)}"
        })

    # Score improvement estimate
    improvement = min(len(suggestions) * 8, 35)

    return {
        "original_lines":  len(lines),
        "rewritten_cv":    '\n'.join(rewritten_lines),
        "suggestions":     suggestions,
        "issues_count":    len(suggestions),
        "power_verbs":     POWER_VERBS[:10],
        "score_boost_est": improvement,
        "missing_sections": missing_sections,
    }


@app.route('/api/ai-suggestions', methods=['POST'])
def ai_suggestions():
    try:
        data = request.get_json()
        cv_text = data.get("cv_text", "").strip()
        if not cv_text:
            return jsonify({"error": "CV text khali hai"}), 400
        result = analyze_cv_for_suggestions(cv_text)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ═══════════════════════════════════════════════════════════════════════════════
# FEATURE 2: CV HISTORY TRACKING (file-based storage)
# ═══════════════════════════════════════════════════════════════════════════════

HISTORY_FILE = "cv_history.json"

def load_history() -> list:
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r") as f:
        return json.load(f)

def save_history(history: list):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

def calculate_quick_score(cv_text: str) -> int:
    """Fast ATS score estimate."""
    score = 0
    words = len(cv_text.split())
    skills = ["python","javascript","react","sql","git","docker","aws","machine learning",
              "html","css","node","flask","mongodb","linux","typescript"]
    skill_count = sum(1 for s in skills if s in cv_text.lower())
    power_words = ["developed","led","built","improved","managed","designed","implemented"]
    power_count = sum(1 for p in power_words if p in cv_text.lower())

    score += min(skill_count * 3, 40)
    score += min(power_count * 4, 25)
    score += 15 if words >= 400 else (10 if words >= 200 else 5)
    score += min(len(re.findall(r'\b\d+\b', cv_text)) * 2, 20)
    return min(score, 100)

def extract_skills_count(cv_text: str) -> int:
    skills = ["python","javascript","react","sql","git","docker","aws","machine learning",
              "html","css","node.js","flask","mongodb","linux","typescript","postgresql",
              "django","kubernetes","ci/cd","rest api","java","c++","tensorflow","pandas"]
    return sum(1 for s in skills if s in cv_text.lower())


@app.route('/api/history/save', methods=['POST'])
def save_cv():
    try:
        data = request.get_json()
        cv_text = data.get("cv_text", "").strip()
        label   = data.get("label", "Untitled CV").strip()
        if not cv_text:
            return jsonify({"error": "CV text khali hai"}), 400

        history = load_history()
        entry = {
            "id":          str(uuid.uuid4())[:8],
            "label":       label,
            "date":        datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "timestamp":   datetime.now().isoformat(),
            "ats_score":   calculate_quick_score(cv_text),
            "skill_count": extract_skills_count(cv_text),
            "word_count":  len(cv_text.split()),
            "cv_snippet":  cv_text[:200] + ("..." if len(cv_text) > 200 else ""),
            "cv_text":     cv_text,
        }
        history.insert(0, entry)
        history = history[:20]  # Keep last 20 versions
        save_history(history)
        return jsonify({"message": "CV saved!", "entry": entry}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/history/list', methods=['GET'])
def list_history():
    try:
        history = load_history()
        # Don't return full cv_text in list (too heavy)
        lite = [{k: v for k, v in e.items() if k != 'cv_text'} for e in history]
        return jsonify({"history": lite, "count": len(lite)}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/history/<entry_id>', methods=['GET'])
def get_history_entry(entry_id):
    try:
        history = load_history()
        entry = next((e for e in history if e["id"] == entry_id), None)
        if not entry:
            return jsonify({"error": "Entry not found"}), 404
        return jsonify(entry), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/history/<entry_id>', methods=['DELETE'])
def delete_history_entry(entry_id):
    try:
        history = load_history()
        history = [e for e in history if e["id"] != entry_id]
        save_history(history)
        return jsonify({"message": "Deleted"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ═══════════════════════════════════════════════════════════════════════════════
# FEATURE 3: INDUSTRY-SPECIFIC SCORING
# ═══════════════════════════════════════════════════════════════════════════════

INDUSTRY_PROFILES = {
    "tech": {
        "label": "Technology / Software",
        "icon":  "💻",
        "required_skills": ["python","javascript","git","sql","rest api","docker","linux","algorithms","data structures"],
        "bonus_skills":    ["aws","kubernetes","machine learning","typescript","react","node.js","microservices","ci/cd"],
        "keywords":        ["scalable","agile","open source","api","backend","frontend","full stack","performance","deployment"],
        "soft_skills":     ["problem solving","teamwork","communication","continuous learning"],
        "weights":         {"skills": 40, "keywords": 25, "soft": 15, "structure": 20},
        "tips": [
            "GitHub profile aur open source contributions mention karo",
            "System design aur scalability projects highlight karo",
            "Tech stack clearly list karo — recruiters scan karte hain",
        ]
    },
    "finance": {
        "label": "Finance / Banking",
        "icon":  "💰",
        "required_skills": ["excel","sql","python","financial modeling","data analysis","reporting","bloomberg","risk management"],
        "bonus_skills":    ["power bi","tableau","vba","r","accounting","auditing","valuation","forecasting"],
        "keywords":        ["revenue","profit","budget","compliance","regulatory","portfolio","investment","analysis","metrics"],
        "soft_skills":     ["analytical","detail-oriented","communication","integrity","time management"],
        "weights":         {"skills": 30, "keywords": 30, "soft": 20, "structure": 20},
        "tips": [
            "Quantify financial impact: '$2M cost reduction', '15% revenue growth'",
            "Certifications mention karo: CFA, CPA, FRM",
            "Compliance aur regulatory knowledge highlight karo",
        ]
    },
    "medical": {
        "label": "Healthcare / Medical",
        "icon":  "🏥",
        "required_skills": ["patient care","clinical documentation","emr","medical terminology","hipaa","diagnosis","treatment"],
        "bonus_skills":    ["python","data analysis","research","statistics","sql","healthcare it","telemedicine"],
        "keywords":        ["patient","clinical","healthcare","diagnosis","treatment","research","protocol","evidence-based"],
        "soft_skills":     ["empathy","communication","attention to detail","teamwork","critical thinking","ethics"],
        "weights":         {"skills": 35, "keywords": 30, "soft": 25, "structure": 10},
        "tips": [
            "Licenses aur certifications clearly mention karo",
            "Patient outcomes aur improvements quantify karo",
            "Research publications ya clinical experience highlight karo",
        ]
    },
    "marketing": {
        "label": "Marketing / Digital",
        "icon":  "📣",
        "required_skills": ["seo","google analytics","social media","content marketing","email marketing","copywriting","campaigns"],
        "bonus_skills":    ["google ads","facebook ads","hubspot","salesforce","a/b testing","crm","photoshop","data analysis"],
        "keywords":        ["engagement","conversion","roi","brand","audience","campaign","growth","leads","revenue","traffic"],
        "soft_skills":     ["creativity","communication","analytical","adaptable","collaboration","presentation"],
        "weights":         {"skills": 30, "keywords": 35, "soft": 20, "structure": 15},
        "tips": [
            "Campaign results with numbers: 'CTR 3.5%', '200% ROI'",
            "Portfolio ya case studies ka link add karo",
            "Tools clearly list karo: HubSpot, Mailchimp, Canva, etc.",
        ]
    },
    "education": {
        "label": "Education / Teaching",
        "icon":  "📚",
        "required_skills": ["curriculum development","lesson planning","classroom management","assessment","lms","communication"],
        "bonus_skills":    ["e-learning","instructional design","data analysis","python","research","mentoring","special education"],
        "keywords":        ["students","learning","teaching","curriculum","assessment","outcomes","development","training","coaching"],
        "soft_skills":     ["patience","communication","empathy","creativity","leadership","adaptability","mentoring"],
        "weights":         {"skills": 25, "keywords": 30, "soft": 30, "structure": 15},
        "tips": [
            "Student outcomes aur improvements mention karo",
            "Teaching methodologies aur innovations highlight karo",
            "Certifications ya degrees clearly list karo",
        ]
    },
}

def score_for_industry(cv_text: str, industry: str) -> dict:
    profile = INDUSTRY_PROFILES.get(industry, INDUSTRY_PROFILES["tech"])
    cv_lower = cv_text.lower()
    weights  = profile["weights"]

    # Skills score
    req_found   = [s for s in profile["required_skills"] if s in cv_lower]
    bonus_found = [s for s in profile["bonus_skills"]    if s in cv_lower]
    skills_pct  = len(req_found) / max(len(profile["required_skills"]), 1)
    bonus_boost = min(len(bonus_found) * 3, 15)
    skills_score = min(round(skills_pct * weights["skills"]) + bonus_boost, weights["skills"])

    # Keywords score
    kw_found   = [k for k in profile["keywords"] if k in cv_lower]
    kw_score   = min(round((len(kw_found) / max(len(profile["keywords"]), 1)) * weights["keywords"]), weights["keywords"])

    # Soft skills score
    soft_found = [s for s in profile["soft_skills"] if s in cv_lower]
    soft_score = min(round((len(soft_found) / max(len(profile["soft_skills"]), 1)) * weights["soft"]), weights["soft"])

    # Structure score (sections present)
    sections_found = sum(1 for s in ["experience","education","skills","projects","summary"] if s in cv_lower)
    struct_score   = min(round((sections_found / 5) * weights["structure"]), weights["structure"])

    total = skills_score + kw_score + soft_score + struct_score
    grade = "A+" if total>=85 else "A" if total>=75 else "B+" if total>=65 else "B" if total>=55 else "C" if total>=45 else "D"

    missing_req  = [s for s in profile["required_skills"] if s not in cv_lower][:5]
    missing_soft = [s for s in profile["soft_skills"]      if s not in cv_lower][:3]

    return {
        "industry":       industry,
        "industry_label": profile["label"],
        "industry_icon":  profile["icon"],
        "total_score":    total,
        "grade":          grade,
        "breakdown": {
            "Skills":      {"score": skills_score, "max": weights["skills"],
                            "found": req_found, "bonus": bonus_found},
            "Keywords":    {"score": kw_score,    "max": weights["keywords"], "found": kw_found},
            "Soft Skills": {"score": soft_score,  "max": weights["soft"],     "found": soft_found},
            "Structure":   {"score": struct_score,"max": weights["structure"]},
        },
        "missing_required": missing_req,
        "missing_soft":     missing_soft,
        "industry_tips":    profile["tips"],
    }


@app.route('/api/industry-score', methods=['POST'])
def industry_score():
    try:
        data = request.get_json()
        cv_text  = data.get("cv_text", "").strip()
        industry = data.get("industry", "tech").strip()

        if not cv_text:
            return jsonify({"error": "CV text khali hai"}), 400

        # Score for selected + compare all
        selected = score_for_industry(cv_text, industry)
        all_scores = {
            ind: score_for_industry(cv_text, ind)["total_score"]
            for ind in INDUSTRY_PROFILES
        }
        best_fit = max(all_scores, key=all_scores.get)

        return jsonify({
            **selected,
            "all_industry_scores": all_scores,
            "best_fit_industry":   best_fit,
            "best_fit_label":      INDUSTRY_PROFILES[best_fit]["label"],
            "best_fit_icon":       INDUSTRY_PROFILES[best_fit]["icon"],
            "available_industries": {k: {"label": v["label"], "icon": v["icon"]}
                                     for k, v in INDUSTRY_PROFILES.items()},
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ═══════════════════════════════════════════════════════════════════════════════
# HEALTH CHECK
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "phase": 3, "features": ["ai-suggestions","history","industry-score"]}), 200


if __name__ == '__main__':
    app.run(debug=True, port=5000)
