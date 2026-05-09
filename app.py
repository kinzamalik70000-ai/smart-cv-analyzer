from flask import Flask, render_template, request, jsonify, flash, redirect, url_for, session
import html
import os
from werkzeug.utils import secure_filename
import PyPDF2
import docx
import re
import json
import uuid
from datetime import datetime

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx'}

app = Flask(__name__)
app.secret_key = 'replace-me-with-a-secret-key'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ==================== SKILL DETECTION DATABASE ====================
SKILLS_DATABASE = {
    # Programming Languages
    'Python': ['python', 'py', 'django', 'flask', 'fastapi', 'pandas', 'numpy', 'pytorch', 'tensorflow'],
    'Java': ['java', 'spring', 'maven', 'gradle', 'junit', 'hibernate'],
    'JavaScript': ['javascript', 'js', 'node.js', 'nodejs', 'npm', 'webpack'],
    'React': ['react', 'react.js', 'jsx', 'redux', 'nextjs', 'next.js'],
    'SQL': ['sql', 'mysql', 'postgresql', 'oracle', 'sqlite', 'tsql'],
    'HTML': ['html', 'html5'],
    'CSS': ['css', 'css3', 'sass', 'scss', 'bootstrap', 'tailwind'],
    'C++': ['c++', 'cpp', 'c plus plus'],
    'C#': ['c#', 'csharp', '.net', 'dotnet', 'unity'],
    'TypeScript': ['typescript', 'ts'],
    'PHP': ['php', 'laravel', 'symfony'],
    'Ruby': ['ruby', 'rails', 'ruby on rails'],
    'Go': ['golang', 'go lang'],
    'Rust': ['rust'],
    'Swift': ['swift', 'ios'],
    'Kotlin': ['kotlin'],
    
    # Databases
    'MongoDB': ['mongodb', 'mongo'],
    'Firebase': ['firebase', 'firestore'],
    'Redis': ['redis'],
    'PostgreSQL': ['postgresql', 'postgres', 'psql'],
    'MySQL': ['mysql'],
    
    # Tools & Platforms
    'Git': ['git', 'github', 'gitlab', 'bitbucket'],
    'Docker': ['docker', 'kubernetes', 'k8s', 'container'],
    'AWS': ['aws', 'amazon web services', 'ec2', 's3', 'lambda'],
    'Azure': ['azure', 'microsoft azure'],
    'Google Cloud': ['google cloud', 'gcp', 'cloud'],
    'Linux': ['linux', 'unix', 'bash', 'shell'],
    'REST API': ['rest', 'api', 'restful', 'graphql'],
    'CI/CD': ['ci/cd', 'cicd', 'jenkins', 'gitlab ci', 'github actions'],
    'Machine Learning': ['machine learning', 'ml', 'deep learning', 'ai', 'artificial intelligence'],
    'Data Analysis': ['data analysis', 'analytics', 'powerbi', 'tableau', 'looker'],
}


# ─── Skill Roadmaps Database ───────────────────────────────────────────────────
# Each role has: required skills + learning resources

ROLE_ROADMAPS = {
    "software engineer": {
        "core":     ["python", "javascript", "data structures", "algorithms", "git", "sql", "rest api", "linux"],
        "frontend": ["html", "css", "react", "typescript", "responsive design"],
        "backend":  ["node.js", "django", "flask", "postgresql", "mongodb", "docker"],
        "devops":   ["aws", "ci/cd", "kubernetes", "terraform"],
    },
    "data scientist": {
        "core":     ["python", "statistics", "machine learning", "pandas", "numpy", "sql", "data analysis"],
        "ml":       ["scikit-learn", "tensorflow", "pytorch", "deep learning", "nlp"],
        "viz":      ["matplotlib", "seaborn", "tableau", "power bi"],
        "tools":    ["jupyter", "git", "docker", "spark"],
    },
    "frontend developer": {
        "core":     ["html", "css", "javascript", "responsive design", "git"],
        "frameworks":["react", "vue", "angular", "typescript", "next.js"],
        "tools":    ["webpack", "vite", "figma", "rest api", "graphql"],
        "advanced": ["performance optimization", "accessibility", "testing", "pwa"],
    },
    "backend developer": {
        "core":     ["python", "java", "node.js", "sql", "rest api", "git", "linux"],
        "databases":["postgresql", "mongodb", "redis", "mysql"],
        "tools":    ["docker", "aws", "nginx", "microservices", "message queues"],
        "advanced": ["system design", "caching", "security", "ci/cd"],
    },
    "full stack developer": {
        "core":     ["html", "css", "javascript", "python", "sql", "git", "rest api"],
        "frontend": ["react", "typescript", "responsive design"],
        "backend":  ["node.js", "django", "flask", "postgresql", "mongodb"],
        "devops":   ["docker", "aws", "ci/cd", "linux"],
    },
    "mobile developer": {
        "core":     ["java", "kotlin", "swift", "react native", "flutter", "git"],
        "android":  ["android sdk", "firebase", "retrofit", "room database"],
        "ios":      ["xcode", "swiftui", "core data", "combine"],
        "tools":    ["rest api", "json", "sqlite", "testing"],
    },
    "devops engineer": {
        "core":     ["linux", "bash", "git", "docker", "kubernetes", "aws"],
        "tools":    ["jenkins", "gitlab ci", "terraform", "ansible", "prometheus"],
        "cloud":    ["azure", "gcp", "s3", "ec2", "load balancing"],
        "advanced": ["security", "monitoring", "microservices", "networking"],
    },
    "cybersecurity": {
        "core":     ["networking", "linux", "python", "cryptography", "firewalls"],
        "tools":    ["wireshark", "nmap", "metasploit", "burp suite", "kali linux"],
        "certs":    ["comptia security+", "ceh", "cissp", "oscp"],
        "advanced": ["penetration testing", "incident response", "siem", "soc"],
    },
    "general": {
        "core":     ["python", "sql", "git", "linux", "rest api", "data structures"],
        "web":      ["html", "css", "javascript", "react"],
        "tools":    ["docker", "aws", "postgresql", "mongodb"],
        "soft":     ["agile", "scrum", "communication", "project management"],
    },
}

# Priority levels for skills
SKILL_PRIORITY = {
    "high":   ["python", "javascript", "sql", "git", "react", "node.js", "docker", "aws",
               "machine learning", "data analysis", "rest api", "typescript", "linux"],
    "medium": ["postgresql", "mongodb", "redis", "django", "flask", "vue", "angular",
               "kubernetes", "ci/cd", "terraform", "tensorflow", "pytorch"],
    "low":    ["graphql", "spark", "hadoop", "ansible", "prometheus", "grafana",
               "elasticsearch", "cassandra", "rabbitmq"],
}

# Learning resources per skill
LEARNING_RESOURCES = {
    "python":           {"platform": "freeCodeCamp",  "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/",  "time": "3–4 months"},
    "javascript":       {"platform": "freeCodeCamp",  "url": "https://www.freecodecamp.org/learn/javascript-algorithms-and-data-structures/", "time": "3–4 months"},
    "react":            {"platform": "React Docs",    "url": "https://react.dev/learn",                                               "time": "2–3 months"},
    "sql":              {"platform": "SQLZoo",        "url": "https://sqlzoo.net/",                                                   "time": "1–2 months"},
    "git":              {"platform": "Pro Git Book",  "url": "https://git-scm.com/book/en/v2",                                       "time": "2–3 weeks"},
    "docker":           {"platform": "Docker Docs",   "url": "https://docs.docker.com/get-started/",                                 "time": "3–4 weeks"},
    "aws":              {"platform": "AWS Free Tier", "url": "https://aws.amazon.com/free/",                                         "time": "2–3 months"},
    "machine learning": {"platform": "Coursera (Andrew Ng)", "url": "https://www.coursera.org/specializations/machine-learning-introduction", "time": "3 months"},
    "typescript":       {"platform": "TypeScript Docs","url": "https://www.typescriptlang.org/docs/",                                "time": "3–4 weeks"},
    "node.js":          {"platform": "NodeJS.org",    "url": "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs",   "time": "1–2 months"},
    "kubernetes":       {"platform": "Kubernetes Docs","url": "https://kubernetes.io/docs/tutorials/",                               "time": "2–3 months"},
    "linux":            {"platform": "Linux Journey", "url": "https://linuxjourney.com/",                                            "time": "1–2 months"},
    "postgresql":       {"platform": "PostgreSQL Tutorial","url":"https://www.postgresqltutorial.com/",                              "time": "3–4 weeks"},
    "django":           {"platform": "Django Docs",   "url": "https://docs.djangoproject.com/en/stable/intro/tutorial01/",           "time": "1–2 months"},
    "tensorflow":       {"platform": "TensorFlow",    "url": "https://www.tensorflow.org/tutorials",                                 "time": "2–3 months"},
    "data analysis":    {"platform": "Kaggle",        "url": "https://www.kaggle.com/learn/pandas",                                  "time": "1–2 months"},
    "agile":            {"platform": "Atlassian",     "url": "https://www.atlassian.com/agile",                                      "time": "1–2 weeks"},
    "default":          {"platform": "YouTube / Udemy","url": "https://www.udemy.com",                                               "time": "varies"},
}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_pdf(pdf_path):
    text_parts = []
    with open(pdf_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
    return '\n'.join(text_parts).strip()


def extract_text_from_docx(docx_path):
    doc = docx.Document(docx_path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return '\n'.join(paragraphs).strip()


def extract_text_from_file(file_path):
    extension = file_path.rsplit('.', 1)[1].lower()
    if extension == 'pdf':
        return extract_text_from_pdf(file_path)
    if extension == 'docx':
        return extract_text_from_docx(file_path)
    return ''


def format_resume_text(text):
    escaped = html.escape(text)
    keywords = [
        'summary', 'objective', 'experience', 'education', 'skills',
        'projects', 'certifications', 'achievements', 'contact', 'profile'
    ]
    formatted_lines = []
    for line in escaped.splitlines():
        stripped = line.strip()
        if not stripped:
            formatted_lines.append('')
            continue

        lower = stripped.lower()
        heading = (
            stripped.isupper() and len(stripped) <= 80
        ) or any(lower == kw or lower.startswith(kw + ':') for kw in keywords)
        if heading:
            formatted_lines.append(f'<span class="highlight">{stripped}</span>')
        else:
            formatted_lines.append(stripped)

    return '<br>'.join(formatted_lines)


# ==================== ANALYSIS FUNCTIONS ====================
def detect_skills(text):
    """Detect skills from resume text"""
    text_lower = text.lower()
    found_skills = []
    
    for skill, keywords in SKILLS_DATABASE.items():
        for keyword in keywords:
            if re.search(r'\b' + re.escape(keyword) + r'\b', text_lower):
                if skill not in found_skills:
                    found_skills.append(skill)
                break
    
    return found_skills


def calculate_ats_score(resume_text):
    """Calculate ATS compatibility score (0-100)"""
    score = 50  # Base score
    
    # Check for proper sections
    sections = ['experience', 'education', 'skills', 'contact', 'summary']
    text_lower = resume_text.lower()
    
    for section in sections:
        if section in text_lower:
            score += 8
    
    # Check for formatting indicators (bullet points, clean structure)
    if '\n' in resume_text and len(resume_text.split('\n')) > 5:
        score += 5
    
    # Check for proper email/phone format
    if re.search(r'[\w\.-]+@[\w\.-]+\.\w+', resume_text) or re.search(r'\+?1?\d{9,15}', resume_text):
        score += 5
    
    # Check for dates
    if re.search(r'\b(20\d{2}|19\d{2})\b', resume_text):
        score += 5
    
    # Reduce score if too short
    if len(resume_text) < 200:
        score -= 15
    
    return min(100, max(0, score))


def calculate_skills_score(found_skills, job_description=''):
    """Calculate skills match score (0-100)"""
    if not found_skills:
        return 20
    
    base_score = min(len(found_skills) * 6, 70)
    
    if job_description:
        job_lower = job_description.lower()
        matched = 0
        for skill in found_skills:
            if skill.lower() in job_lower:
                matched += 1
        
        if found_skills:
            match_rate = matched / len(found_skills)
            bonus = match_rate * 30
            base_score = min(100, base_score + bonus)
    
    return min(100, base_score)


def calculate_job_match_score(resume_text, job_description):
    """Calculate job role match score (0-100)"""
    if not job_description:
        return 50
    
    resume_lower = resume_text.lower()
    job_lower = job_description.lower()
    
    # Extract key terms from job description
    job_keywords = re.findall(r'\b[a-z]{4,}\b', job_lower)
    matched_keywords = sum(1 for kw in set(job_keywords) if kw in resume_lower)
    
    if job_keywords:
        match_percentage = (matched_keywords / len(set(job_keywords))) * 100
        return min(100, match_percentage)
    
    return 50


def calculate_overall_score(ats_score, skills_score, job_match_score):
    """Calculate weighted overall score"""
    return int((ats_score * 0.3 + skills_score * 0.4 + job_match_score * 0.3))


def get_missing_keywords(found_skills, job_description):
    """Get missing important skills/keywords"""
    if not job_description:
        return ['Add more technical skills', 'Include certifications', 'Highlight achievements']
    
    missing = []
    important_keywords = [
        'leadership', 'management', 'project management', 'agile', 'scrum',
        'communication', 'team work', 'problem solving', 'critical thinking',
        'automation', 'optimization', 'performance', 'security'
    ]
    
    job_lower = job_description.lower()
    found_skills_lower = [s.lower() for s in found_skills]
    
    for keyword in important_keywords:
        if keyword in job_lower and keyword not in found_skills_lower:
            missing.append(keyword.title())
            if len(missing) >= 8:
                break
    
    return missing if missing else ['Add more technical skills', 'Include relevant certifications']


def get_job_role_match_text(found_skills, job_description=''):
    """Generate job role match analysis"""
    if not found_skills:
        return "Resume lacks specific technical skills. Consider adding relevant technologies and tools you have experience with."
    
    tech_skills = len(found_skills)
    
    if not job_description:
        return f"Your resume contains {tech_skills} technical skills. Best suited for roles requiring diverse technical expertise in {''.join(found_skills[:3])} and related technologies."
    
    job_lower = job_description.lower()
    matched_skills = [s for s in found_skills if s.lower() in job_lower]
    match_rate = len(matched_skills) / len(found_skills) if found_skills else 0
    
    if match_rate >= 0.7:
        return f"Strong fit for this role. Your skills ({', '.join(matched_skills[:3])}) align well with the job requirements. You have {len(matched_skills)} of the key skills mentioned."
    elif match_rate >= 0.4:
        return f"Moderate fit for this role. You have some key skills ({', '.join(matched_skills[:2])}) but may need to strengthen in other areas mentioned in the job description."
    else:
        return f"Limited fit for this role. Your technical skills don't strongly align with the job requirements. Consider gaining experience in the technologies mentioned."


def get_suggestions(resume_text, found_skills, ats_score, skills_score, job_description=''):
    """Generate improvement suggestions"""
    suggestions = []
    
    # Suggestion 1: Skills
    if skills_score < 60:
        missing = get_missing_keywords(found_skills, job_description)
        if missing:
            suggestions.append({
                "title": "Add More Technical Skills",
                "detail": f"Your resume has {len(found_skills)} skills. Try to add: {', '.join(missing[:3])} to improve your profile."
            })
    else:
        suggestions.append({
            "title": "Strong Technical Foundation",
            "detail": f"Great! You have {len(found_skills)} technical skills. Consider highlighting your strongest achievements with each technology."
        })
    
    # Suggestion 2: Formatting
    if ats_score < 60:
        suggestions.append({
            "title": "Improve Resume Formatting",
            "detail": "Add clear section headers like EXPERIENCE, EDUCATION, SKILLS, and CONTACT for better ATS scanning. Use bullet points for readability."
        })
    else:
        suggestions.append({
            "title": "Format is Optimal",
            "detail": "Your resume formatting is ATS-friendly. Keep the clean structure and ensure consistency in font and spacing."
        })
    
    # Suggestion 3: Content
    if len(resume_text) < 300:
        suggestions.append({
            "title": "Expand Your Content",
            "detail": "Your resume is quite brief. Add more details about your projects, achievements, and quantifiable results from your work experience."
        })
    else:
        suggestions.append({
            "title": "Detailed Experience",
            "detail": "Good! Your resume has substantial content. Now focus on adding numbers and metrics to your achievements (e.g., 'Improved performance by 40%')."
        })
    
    # Suggestion 4: Job-specific (if job description provided)
    if job_description:
        if get_missing_keywords(found_skills, job_description):
            missing_kw = get_missing_keywords(found_skills, job_description)[0]
            suggestions.append({
                "title": "Match Job Requirements",
                "detail": f"The job posting mentions {missing_kw}. Highlight relevant experience or consider gaining skills in this area."
            })
        else:
            suggestions.append({
                "title": "Perfect Alignment",
                "detail": "Your resume strongly aligns with the job description. Customize your cover letter to emphasize the top 3-4 matching skills."
            })
    
    # Suggestion 5: General improvement
    suggestions.append({
        "title": "Add Quantifiable Results",
        "detail": "Replace vague descriptions with specific metrics. Instead of 'improved system', say 'improved system performance by 35%'."
    })
    
    return suggestions[:5]


# ─── Helpers ───────────────────────────────────────────────────────────────────

def extract_present_skills(text: str) -> set:
    """Extract skills already present in CV."""
    all_skills = set()
    for level_skills in SKILL_PRIORITY.values():
        all_skills.update(level_skills)
    for roadmap in ROLE_ROADMAPS.values():
        for skills in roadmap.values():
            all_skills.update(skills)

    text_lower = text.lower()
    found = set()
    for skill in all_skills:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found.add(skill)
    return found


def detect_target_role(cv_text: str, target_role: str = "") -> str:
    """Detect or use provided target role."""
    if target_role.strip():
        role_lower = target_role.lower()
        for role in ROLE_ROADMAPS:
            if role in role_lower or role_lower in role:
                return role
        return "general"

    # Auto-detect from CV text
    cv_lower = cv_text.lower()
    scores = {}
    for role, roadmap in ROLE_ROADMAPS.items():
        if role == "general":
            continue
        count = 0
        for skill_list in roadmap.values():
            for skill in skill_list:
                if re.search(r'\b' + re.escape(skill) + r'\b', cv_lower):
                    count += 1
        scores[role] = count

    if scores:
        best = max(scores, key=scores.get)
        if scores[best] > 0:
            return best
    return "general"


def get_missing_skills(cv_skills: set, target_role: str) -> dict:
    """Get categorized missing skills for the target role."""
    roadmap = ROLE_ROADMAPS.get(target_role, ROLE_ROADMAPS["general"])
    missing_by_category = {}

    for category, skills in roadmap.items():
        missing = [s for s in skills if s not in cv_skills]
        if missing:
            missing_by_category[category] = missing

    return missing_by_category


def prioritize_skills(missing_by_category: dict) -> list:
    """Return flat prioritized list of missing skills."""
    result = []
    seen = set()

    def add_skill(skill, priority):
        if skill not in seen:
            resource = LEARNING_RESOURCES.get(skill, LEARNING_RESOURCES["default"])
            result.append({
                "skill": skill,
                "priority": priority,
                "platform": resource["platform"],
                "url": resource["url"],
                "time": resource["time"],
            })
            seen.add(skill)

    # High priority first
    for skill in SKILL_PRIORITY["high"]:
        for cat_skills in missing_by_category.values():
            if skill in cat_skills:
                add_skill(skill, "high")

    # Medium
    for skill in SKILL_PRIORITY["medium"]:
        for cat_skills in missing_by_category.values():
            if skill in cat_skills:
                add_skill(skill, "medium")

    # Remaining (low priority)
    for cat_skills in missing_by_category.values():
        for skill in cat_skills:
            add_skill(skill, "low")

    return result


def build_learning_path(prioritized: list) -> list:
    """Build a 3-phase learning path."""
    high   = [s for s in prioritized if s["priority"] == "high"][:3]
    medium = [s for s in prioritized if s["priority"] == "medium"][:3]
    low    = [s for s in prioritized if s["priority"] == "low"][:2]

    path = []
    if high:
        path.append({"phase": 1, "label": "Immediate Focus", "skills": high,
                     "color": "red", "timeline": "1–2 months"})
    if medium:
        path.append({"phase": 2, "label": "Short Term Growth", "skills": medium,
                     "color": "amber", "timeline": "2–3 months"})
    if low:
        path.append({"phase": 3, "label": "Long Term Mastery", "skills": low,
                     "color": "blue", "timeline": "3–6 months"})
    return path


@app.route('/')
def home():
    if session.get('logged_in'):
        return redirect(url_for('upload_resume'))
    return render_template('home.html')


@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('index.html')


@app.route('/analyzer')
def analyzer():
    """Serve the analyzer page"""
    return render_template('analyzer.html')


@app.route('/job_match')
@app.route('/job_match.html')
def job_match():
    return redirect(url_for('analyzer'))


@app.route('/missing-skills')
@app.route('/missing_skills')
def missing_skills_page():
    return render_template('missing_skills.html')


@app.route('/results-dashboard')
def results_dashboard():
    return render_template('results_dashboard.html')


@app.route('/ai-suggestions')
def ai_suggestions_page():
    return render_template('ai_suggestions.html')


@app.route('/cv-history')
def cv_history_page():
    return render_template('cv_history.html')


@app.route('/industry-score')
def industry_score_page():
    return render_template('industry_score.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    """Main analysis API endpoint"""
    try:
        data = request.get_json()
        resume_text = data.get('resume_text', '').strip()
        job_description = data.get('job_description', '').strip()
        
        # Validation
        if not resume_text or len(resume_text) < 50:
            return jsonify({'error': 'Resume text must be at least 50 characters'}), 400
        
        # Run analysis
        found_skills = detect_skills(resume_text)
        ats_score = calculate_ats_score(resume_text)
        skills_score = calculate_skills_score(found_skills, job_description)
        job_match_score = calculate_job_match_score(resume_text, job_description)
        overall_score = calculate_overall_score(ats_score, skills_score, job_match_score)
        
        # Get additional data
        missing_keywords = get_missing_keywords(found_skills, job_description)
        job_role_match = get_job_role_match_text(found_skills, job_description)
        suggestions = get_suggestions(resume_text, found_skills, ats_score, skills_score, job_description)
        
        # Return JSON response
        response = {
            'ats_score': ats_score,
            'skills_score': skills_score,
            'job_match_score': job_match_score,
            'overall_score': overall_score,
            'skills_found': found_skills,
            'missing_keywords': missing_keywords,
            'job_role_match': job_role_match,
            'suggestions': suggestions
        }
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'admin' and password == 'password':
            session['logged_in'] = True
            return redirect(url_for('upload_resume'))
        else:
            flash('Invalid credentials')
            return redirect(url_for('login'))
    return render_template('login.html')


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        if email:
            flash(f'Password reset link has been sent to {email}. Please check your email.')
            return redirect(url_for('login'))
        else:
            flash('Please enter a valid email address', 'error')
            return redirect(url_for('forgot_password'))
    return render_template('forgot_password.html')


@app.route('/reset-password', methods=['POST'])
def reset_password():
    email = request.form.get('email')
    if email:
        flash(f'If an account exists for {email}, a password reset link has been sent.')
        return redirect(url_for('login'))
    return redirect(url_for('forgot_password'))


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))


@app.route('/upload', methods=['GET', 'POST'])
def upload_resume():
    if not session.get('logged_in'):
        flash('Please log in first')
        return redirect(url_for('login'))
    
    if request.method == 'GET':
        return render_template('index.html')
    
    if 'resume' not in request.files:
        flash('No file part')
        return redirect(request.url)

    file = request.files['resume']

    if file.filename == '':
        flash('No file selected')
        return redirect(request.url)

    if not allowed_file(file.filename):
        flash('Only PDF and DOCX are allowed')
        return redirect(url_for('upload_resume'))

    filename = secure_filename(file.filename)
    save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(save_path)

    extracted_text = extract_text_from_file(save_path)
    if not extracted_text:
        flash('Could not extract text from this file. Please upload a valid PDF or DOCX resume.')
        return redirect(url_for('upload_resume'))

    return render_template('analyzer.html', resume_text=extracted_text)


# ─── Flask Route ───────────────────────────────────────────────────────────────

@app.route('/extract-text', methods=['POST'])
def extract_text():
    """Extract text from uploaded DOCX file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only PDF and DOCX files are allowed'}), 400
        
        # Save temporarily
        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(save_path)
        
        # Extract text
        extracted_text = extract_text_from_file(save_path)
        
        # Clean up
        try:
            os.remove(save_path)
        except:
            pass
        
        return jsonify({'text': extracted_text}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/missing-skills', methods=['POST'])
def missing_skills():
    """
    Missing skills suggestion endpoint.

    Expected JSON:
    {
        "cv_text": "...",
        "target_role": "software engineer"   # optional
    }

    Returns:
    {
        "detected_role": "software engineer",
        "current_skills": [...],
        "missing_by_category": { "core": [...], "frontend": [...] },
        "prioritized_skills": [ { skill, priority, platform, url, time } ],
        "learning_path": [ { phase, label, skills, color, timeline } ],
        "completion_percent": 68,
        "total_required": 20,
        "total_present": 14
    }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data received"}), 400

        cv_text     = data.get("cv_text", "").strip()
        target_role = data.get("target_role", "").strip()

        if not cv_text:
            return jsonify({"error": "CV text is empty"}), 400

        # Process
        cv_skills         = extract_present_skills(cv_text)
        detected_role     = detect_target_role(cv_text, target_role)
        missing_by_cat    = get_missing_skills(cv_skills, detected_role)
        prioritized       = prioritize_skills(missing_by_cat)
        learning_path     = build_learning_path(prioritized)

        roadmap           = ROLE_ROADMAPS.get(detected_role, ROLE_ROADMAPS["general"])
        all_role_skills   = set(s for skills in roadmap.values() for s in skills)
        total_required    = len(all_role_skills)
        total_present     = len(cv_skills & all_role_skills)
        completion_pct    = round((total_present / total_required * 100)) if total_required else 0

        return jsonify({
            "detected_role":      detected_role,
            "current_skills":     sorted(list(cv_skills & all_role_skills)),
            "missing_by_category": missing_by_cat,
            "prioritized_skills": prioritized,
            "learning_path":      learning_path,
            "completion_percent": completion_pct,
            "total_required":     total_required,
            "total_present":      total_present,
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"}), 200


# ═══════════════════════════════════════════════════════════════════════════════
# PHASE 3: AI SUGGESTIONS, HISTORY TRACKING, & INDUSTRY SCORING
# ═══════════════════════════════════════════════════════════════════════════════

# WEAK VERBS REPLACEMENT DATABASE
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
        for weak, strong in WEAK_VERBS.items():
            if weak in line.lower():
                new_line = re.sub(re.escape(weak), strong, new_line, flags=re.IGNORECASE)
                issues_found.append(f"'{weak}' → '{strong}'")
        rewritten_lines.append(new_line)

    full_lower = cv_text.lower()
    for tip in REWRITE_TIPS:
        if re.search(tip["pattern"], full_lower):
            suggestions.append({"issue": tip["issue"], "fix": tip["fix"]})

    missing_sections = []
    for sec in ["summary", "skills", "experience", "projects", "education"]:
        if sec not in full_lower:
            missing_sections.append(sec.title())

    if missing_sections:
        suggestions.append({
            "issue": f"Missing sections: {', '.join(missing_sections)}",
            "fix": f"Add these sections to improve ATS score: {', '.join(missing_sections)}"
        })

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


# ═════════════════════════════════════════════════════════════════════════════
# CV HISTORY TRACKING
# ═════════════════════════════════════════════════════════════════════════════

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
        history = history[:20]
        save_history(history)
        return jsonify({"message": "CV saved!", "entry": entry}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/history/list', methods=['GET'])
def list_history():
    try:
        history = load_history()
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


# ═════════════════════════════════════════════════════════════════════════════
# INDUSTRY-SPECIFIC SCORING
# ═════════════════════════════════════════════════════════════════════════════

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

    req_found   = [s for s in profile["required_skills"] if s in cv_lower]
    bonus_found = [s for s in profile["bonus_skills"]    if s in cv_lower]
    skills_pct  = len(req_found) / max(len(profile["required_skills"]), 1)
    bonus_boost = min(len(bonus_found) * 3, 15)
    skills_score = min(round(skills_pct * weights["skills"]) + bonus_boost, weights["skills"])

    kw_found   = [k for k in profile["keywords"] if k in cv_lower]
    kw_score   = min(round((len(kw_found) / max(len(profile["keywords"]), 1)) * weights["keywords"]), weights["keywords"])

    soft_found = [s for s in profile["soft_skills"] if s in cv_lower]
    soft_score = min(round((len(soft_found) / max(len(profile["soft_skills"]), 1)) * weights["soft"]), weights["soft"])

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


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)