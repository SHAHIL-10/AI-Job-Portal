# TalentLink — LinkedIn-style Job Portal

A full-featured job portal with student and recruiter roles, built with Flask.

## Features
- 🔐 **Login & Signup** — Role-based (Student / Recruiter)
- 👤 **Profile Pages** — Edit bio, skills, experience, education
- 🔗 **Connections** — Connect with other users (like LinkedIn)
- 💼 **Job Feed** — Browse all posted jobs
- 📋 **Apply to Jobs** — Upload resume PDF, write cover letter, get AI skill match score
- 🏢 **Post Jobs** — Recruiters can post job listings with required skills
- 📊 **Recruiter Dashboard** — See all applications, accept/reject candidates
- 🤖 **AI Resume Analyzer** — Matches your skills against job requirements

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

## Demo Flow

### As a Student:
1. Sign up → select "Job Seeker"
2. Edit your profile (add skills, bio, experience)
3. Browse jobs on the feed or Jobs page
4. Click "Apply Now" → upload PDF resume → get skill match %
5. Track applications in your Profile

### As a Recruiter:
1. Sign up → select "Recruiter" → enter company name
2. Click "+ Post a Job" → fill in details + required skills
3. Go to Recruiter Dashboard to see applications
4. Accept or reject candidates

## Project Structure
```
jobportal/
├── app.py                    # Main Flask application
├── requirements.txt
├── database.json             # Auto-created JSON database
├── uploads/                  # Resume PDFs stored here
└── templates/
    ├── base.html             # Shared navbar & styles
    ├── login.html
    ├── signup.html
    ├── feed.html             # Home feed
    ├── profile.html          # My profile
    ├── view_profile.html     # Other user's profile
    ├── jobs.html             # Job listings
    ├── post_job.html         # Recruiter: post a job
    └── recruiter_dashboard.html
```

## Tech Stack
- **Backend**: Python Flask
- **Database**: JSON file (no setup required!)
- **PDF Parsing**: pdfplumber
- **Frontend**: Pure HTML/CSS/JS (no framework needed)
- **Auth**: Session-based with hashed passwords (Werkzeug)
