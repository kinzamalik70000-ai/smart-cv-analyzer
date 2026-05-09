# Smart CV Analyzer - Deployment Guide (Flask)

> This guide will help you deploy your Flask app online for free

---

## STEP 1: Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit - Smart CV Analyzer"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/smart-cv-analyzer
git push -u origin main
```

**Create new repo on GitHub:**
1. Go to github.com → Click "New" → Repo name: `smart-cv-analyzer`
2. Copy the clone link and run the commands above

---

## STEP 2: Deploy on RENDER.COM (Free)

### 2.1 - Create Render Account
1. Go to **render.com**
2. Sign up with GitHub (easiest authentication)

### 2.2 - Update requirements.txt

Add these dependencies:
```
Flask>=2.0
PyPDF2>=3.0
python-docx>=0.8.11
flask-cors>=4.0
gunicorn>=20.1.0
```

> `gunicorn` is required for production server

### 2.3 - Create Web Service on Render

1. Go to Render dashboard → Click **"New +"** → Click **"Web Service"**
2. Connect your GitHub repo (`smart-cv-analyzer`)
3. Fill in these details:

| Field | Value |
|-------|-------|
| **Name** | smart-cv-analyzer |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app` |
| **Region** | Singapore (or closest to you) |
| **Plan** | Free |

4. Click **"Create Web Service"**
5. Wait 2-3 minutes for deployment ✅

### 2.4 - Get Your Live URL

After deployment completes, you'll get:
```
https://smart-cv-analyzer.onrender.com
```

> **Note:** First load will be slow (30-45 seconds) - this is normal for free tier

---

## STEP 3: Update App Config for Production

Update **app.py** for production:

```python
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-key-change-me')

# Production CORS
if os.environ.get('FLASK_ENV') == 'production':
    from flask_cors import CORS
    CORS(app)
```

---

## STEP 4: Custom Domain (Optional)

1. Buy a domain (Namecheap, GoDaddy, etc.)
2. Go to Render dashboard → Settings → Custom Domain
3. Update DNS settings
4. Free SSL certificate will be added automatically ✅

---

## STEP 5: Add README to GitHub

Create file: `README.md`

```markdown
# Smart CV Analyzer

🚀 **Live Demo:** https://smart-cv-analyzer.onrender.com

## Features
- Resume analysis and ATS scoring
- Skills detection
- Job match scoring
- Missing skills roadmap
- AI-powered suggestions

## Tech Stack
- **Backend:** Flask (Python)
- **Frontend:** HTML/CSS/JavaScript
- **Deployment:** Render

## Local Setup
\`\`\`bash
git clone https://github.com/YOUR_USERNAME/smart-cv-analyzer
cd smart-cv-analyzer
pip install -r requirements.txt
python app.py
# Open: http://localhost:5000
\`\`\`

## Auto Deployment
Push to GitHub and Render auto-deploys automatically.

---

## File Structure
\`\`\`
smart-cv-analyzer/
├── app.py
├── phase3_routes.py
├── requirements.txt
├── static/
│   └── style.css
├── templates/
│   ├── home.html
│   ├── analyzer.html
│   ├── job_match.html
│   ├── missing_skills.html
│   └── ...
└── uploads/
\`\`\`

## Environment Variables

Create `.env` file for secrets:
\`\`\`
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
\`\`\`
```

---

## Important Notes

⚠️ **Free Tier Limitations:**
- First load: 30-45 seconds (wake-up time)
- 750 hours free per month (enough for unlimited apps)
- Auto-sleep after 15 minutes of inactivity

**Tip:** Before demos/presentations, open the URL 1 minute early to wake up the app

---

## Troubleshooting

### Issue: 502 Bad Gateway
**Solution:** 
- Check logs in Render dashboard → Logs tab
- Check if all required modules are in requirements.txt

### Issue: Static files not loading
**Fix:** Make sure app.py has:
```python
app.static_folder = 'static'
app.template_folder = 'templates'
```

### Issue: Upload folder error
**Fix:** Render doesn't have persistent storage for uploads
- For production: use AWS S3 or similar cloud storage
- For now: uploads work during the session

---

## Production Checklist

- [x] requirements.txt is complete
- [x] Pushed to GitHub
- [x] Deployed on Render
- [x] Tested live URL
- [x] Updated README
- [ ] Add custom domain (optional)
- [ ] Setup database (for future)

---

## Next Steps

1. **Database:** Connect Neon (PostgreSQL)
2. **Cloud Storage:** Store resume files on AWS S3
3. **Email:** Use SendGrid for contact forms
4. **Analytics:** Add Google Analytics

---

**Your App:** https://smart-cv-analyzer.onrender.com

Good luck! 🚀

---

## STEP 6: Final Checklist

- [ ] Create GitHub account → push repo
- [ ] Create Render account → connect GitHub  
- [ ] Add `gunicorn` to requirements.txt
- [ ] Create Web Service on Render
- [ ] **Wait 2-3 minutes** for deployment ✅
- [ ] Test your live URL
- [ ] Update README

---

## Quick Links

| Service | URL |
|---------|-----|
| **GitHub** | https://github.com/new |
| **Render** | https://render.com |
| **Your App** | https://smart-cv-analyzer.onrender.com |

---

**Questions?** Check the troubleshooting section or contact support!
