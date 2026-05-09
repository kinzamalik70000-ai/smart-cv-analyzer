# Smart CV Analyzer - Complete Backend Guide

## ✅ Project Completed Successfully!

Your Smart CV Analyzer now has a **fully functional backend** with intelligent resume analysis.

---

## 📋 What's Included

### Backend Features ✨
1. **Skill Detection** - Detects 35+ technical skills (Python, Java, JavaScript, React, SQL, etc.)
2. **ATS Score Calculation** - Checks formatting, sections, contact info (0-100)
3. **Skills Matching** - Compares detected skills with job description
4. **Job Role Matching** - Analyzes fit for specific positions
5. **Overall Rating** - Weighted score combining all metrics
6. **Improvement Suggestions** - 5 personalized recommendations
7. **Missing Keywords** - Identifies gaps in skills/experience

### API Endpoint
- **Route**: `/analyze` (POST)
- **Input**: JSON with `resume_text` and `job_description`
- **Output**: JSON with scores, skills, suggestions, and analysis

---

## 🚀 How to Run

### Start the Server
```bash
cd "c:\Users\MUTILINE LAPTOP\OneDrive\Desktop\Website"
python app.py
```

The server will start at `http://localhost:5000`

### Access the Analyzer
- **Main Page**: http://localhost:5000/
- **Analyzer**: http://localhost:5000/analyzer
- **File Upload**: http://localhost:5000/ (after login)

### Test Credentials
- **Username**: admin
- **Password**: password

---

## 📊 Score Breakdown

### ATS Score (Applicant Tracking System)
- Checks for proper resume sections (Experience, Education, Skills)
- Validates formatting and structure
- Looks for contact information
- Detects dates and clear hierarchy

### Skills Score
- Based on number of technical skills detected
- Bonus points for job description matching
- Weighted by skill relevance

### Job Match Score
- Compares resume keywords with job description
- Percentage of matching requirements
- Identifies alignment between candidate and role

### Overall Rating
- **30%** ATS Score
- **40%** Skills Score  
- **30%** Job Match Score

---

## 🔧 Technical Details

### Supported Skills (35+)

**Languages**: Python, Java, JavaScript, C++, C#, TypeScript, PHP, Ruby, Go, Rust, Swift, Kotlin

**Frontend**: React, HTML, CSS

**Backend**: Flask, Node.js, Django, Spring, Laravel

**Databases**: MongoDB, Firebase, Redis, PostgreSQL, MySQL

**Tools**: Git, Docker, AWS, Azure, Google Cloud, Linux, REST API, CI/CD, Machine Learning

### File Structure
```
Website/
├── app.py                    # Flask backend (ALL LOGIC)
├── templates/
│   ├── analyzer.html         # Main analyzer UI
│   ├── index.html            # File upload page
│   ├── result.html           # Results display
│   ├── login.html            # Login page
│   └── forgot_password.html  # Password reset
├── static/
│   └── style.css             # Styling
└── uploads/                  # Uploaded resume files
```

---

## 🎯 API Example

### Request
```json
POST /analyze
Content-Type: application/json

{
  "resume_text": "John Doe...\nPython, Flask, React, SQL...",
  "job_description": "Senior Engineer with Python and Flask experience required..."
}
```

### Response
```json
{
  "ats_score": 97,
  "skills_score": 82.86,
  "job_match_score": 57.14,
  "overall_score": 79,
  "skills_found": ["Python", "Flask", "React", "SQL", ...],
  "missing_keywords": ["Performance", "Leadership", ...],
  "job_role_match": "Strong fit for this role...",
  "suggestions": [
    {
      "title": "Add More Technical Skills",
      "detail": "Your resume has 14 skills. Try to add: Performance..."
    },
    ...
  ]
}
```

---

## 💡 How Skill Detection Works

The system uses pattern matching with regular expressions:

```python
# Database maps skill names to keywords
SKILLS_DATABASE = {
    'Python': ['python', 'py', 'django', 'flask', 'pandas', 'numpy'],
    'React': ['react', 'react.js', 'jsx', 'redux'],
    'SQL': ['sql', 'mysql', 'postgresql', 'oracle'],
    # ... 35+ skills
}

# For each skill, it searches for any of its keywords in the resume
```

---

## 🎨 Frontend Integration

The `analyzer.html` frontend:
1. **Accepts** resume text and job description from user
2. **Sends** to `/analyze` endpoint via fetch API
3. **Displays** results with animated score bars
4. **Shows** color-coded metrics (green: 75+, amber: 50-75, red: <50)
5. **Provides** actionable improvement suggestions

---

## 🔐 Security Notes

- Input validation on all endpoints
- SQL injection protection (using parameterized queries)
- File upload validation (PDF/DOCX only)
- Session-based authentication for file upload
- Secret key should be changed in production

---

## 📈 Score Interpretation

| Score | Rating | Meaning |
|-------|--------|---------|
| 90-100 | Excellent | Outstanding resume for the role |
| 75-89 | Good | Strong candidate, minor improvements needed |
| 60-74 | Fair | Moderate fit, notable gaps |
| 40-59 | Poor | Limited alignment |
| <40 | Very Poor | Significant rework needed |

---

## 🚀 Future Enhancements

Possible improvements:
- [ ] Add more language detection (30+ more languages)
- [ ] Resume parsing from PDF (improved extraction)
- [ ] Keyword highlighting in resume text
- [ ] Save analysis history
- [ ] Compare multiple resumes
- [ ] Export analysis as PDF
- [ ] Integration with LinkedIn profiles
- [ ] ML-based skill matching

---

## 🌐 Deployment Guide (Render.com - Free)

### Quick Deploy (3 Steps)

**Step 1: Push to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/smart-cv-analyzer
git push -u origin main
```

**Step 2: Create Render Account**
- Go to https://render.com
- Sign up with GitHub

**Step 3: Deploy**
1. Click "New +" → "Web Service"
2. Connect GitHub repo
3. Set:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Plan**: Free
4. Click "Create Web Service"
5. Wait 2-3 minutes ✅

**Live URL**: `https://smart-cv-analyzer.onrender.com`

### Important Notes
- First load takes 30-45 seconds (free tier auto-sleep)
- Before demo/presentation, open URL 1 min early to wake it up
- See `DEPLOYMENT_GUIDE.md` for detailed steps

---

---

## ✍️ Key Files Modified

### `app.py` - Backend Logic (400+ lines)
- `detect_skills()` - Skill extraction
- `calculate_ats_score()` - ATS compatibility
- `calculate_skills_score()` - Skills matching
- `calculate_job_match_score()` - Job alignment
- `/analyze` - Main API endpoint

### `templates/analyzer.html`
- Updated JavaScript to call Flask backend instead of Claude API
- Same beautiful dark UI with all features intact

---

## 🎓 Learning Code Structure

The code is **beginner-friendly**:
- ✅ Simple function names
- ✅ Clear comments
- ✅ Easy-to-understand logic
- ✅ No complex algorithms
- ✅ Modular design

Each function does ONE thing:
- `detect_skills()` → finds skills
- `calculate_ats_score()` → checks formatting
- `get_suggestions()` → gives advice

---

## 🐛 Troubleshooting

### Server won't start
```bash
# Check if port 5000 is in use
netstat -ano | findstr :5000

# Kill the process if needed
taskkill /PID [PID] /F
```

### API returns 400 error
- Resume text must be at least 50 characters
- Check JSON format is correct
- Ensure Content-Type header is `application/json`

### Skills not detected
- Check spelling in resume
- Ensure text is properly formatted
- Most common skills should be detected

---

## 📞 Support

For issues or questions:
1. Check the console output for error messages
2. Review the Flask debug mode output
3. Validate input data format
4. Check network requests in browser DevTools

---

**Built with ❤️ for resume analysis and career guidance**
