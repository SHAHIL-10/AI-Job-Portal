import os
import json
import uuid
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
import pdfplumber
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "jobportal_secret_key_2024"

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"pdf"}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ===================== JSON DATABASE =====================
DB_FILE = "database.json"

def load_db():
    if not os.path.exists(DB_FILE):
        return {"users": {}, "jobs": [], "applications": []}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=2)

# ===================== JOB SKILLS DATABASE =====================
JOB_SKILLS = {
    "Data Scientist": ["python", "machine learning", "sql", "statistics", "pandas", "numpy", "tensorflow", "data analysis"],
    "Frontend Developer": ["html", "css", "javascript", "react", "typescript", "vue", "tailwind", "figma"],
    "Backend Developer": ["python", "java", "node", "sql", "rest api", "docker", "postgresql", "mongodb"],
    "Full Stack Developer": ["html", "css", "javascript", "react", "node", "sql", "git", "docker"],
    "Cybersecurity Analyst": ["networking", "linux", "nmap", "wireshark", "python", "penetration testing", "firewall", "kali"],
    "DevOps Engineer": ["docker", "kubernetes", "aws", "ci/cd", "linux", "terraform", "jenkins", "git"],
    "Machine Learning Engineer": ["python", "tensorflow", "pytorch", "machine learning", "deep learning", "nlp", "computer vision", "mlops"],
    "Mobile Developer": ["flutter", "react native", "swift", "kotlin", "android", "ios", "firebase", "rest api"],
    "Cloud Engineer": ["aws", "azure", "gcp", "docker", "kubernetes", "terraform", "linux", "networking"],
    "UI/UX Designer": ["figma", "adobe xd", "prototyping", "wireframing", "user research", "sketch", "css", "html"],
    "Database Administrator": ["sql", "postgresql", "mysql", "mongodb", "oracle", "redis", "backup", "performance tuning"],
    "AI Engineer": ["python", "machine learning", "deep learning", "llm", "langchain", "openai", "vector database", "nlp"],
    "Data Analyst": ["sql", "python", "excel", "tableau", "power bi", "statistics", "data visualization", "r"],
    "Product Manager": ["agile", "jira", "roadmap", "user research", "data analysis", "communication", "scrum", "strategy"],
    "QA Engineer": ["testing", "selenium", "pytest", "jira", "automation", "api testing", "performance testing", "agile"],
}

COURSE_SUGGESTIONS = {
    "python": "Python.org or freeCodeCamp",
    "machine learning": "Andrew Ng's ML Course on Coursera",
    "sql": "SQLZoo or Mode Analytics",
    "javascript": "javascript.info",
    "react": "Official React docs",
    "docker": "Docker official getting started",
    "aws": "AWS Free Tier + Skill Builder",
    "figma": "Figma Learn tutorials",
}

# ===================== HELPERS =====================
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def recruiter_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        db = load_db()
        user = db["users"].get(session["user_id"])
        if not user or user.get("role") != "recruiter":
            flash("Access denied. Recruiters only.", "error")
            return redirect(url_for("feed"))
        return f(*args, **kwargs)
    return decorated

# ===================== ROUTES =====================
@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("feed"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = load_db()
        user = None
        for uid, u in db["users"].items():
            if u["email"] == email:
                user = u
                user_id = uid
                break
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user_id
            session["role"] = user["role"]
            session["name"] = user["name"]
            return redirect(url_for("feed"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "student")
        company = request.form.get("company", "").strip()
        db = load_db()
        for u in db["users"].values():
            if u["email"] == email:
                flash("Email already registered.", "error")
                return render_template("signup.html")
        uid = str(uuid.uuid4())
        db["users"][uid] = {
            "id": uid,
            "name": name,
            "email": email,
            "password": generate_password_hash(password),
            "role": role,
            "company": company if role == "recruiter" else "",
            "headline": "",
            "bio": "",
            "skills": [],
            "location": "",
            "avatar": name[0].upper() if name else "U",
            "joined": datetime.now().strftime("%Y-%m-%d"),
            "connections": [],
            "education": "",
            "experience": ""
        }
        save_db(db)
        session["user_id"] = uid
        session["role"] = role
        session["name"] = name
        return redirect(url_for("feed"))
    return render_template("signup.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/feed")
@login_required
def feed():
    db = load_db()
    user = db["users"][session["user_id"]]
    jobs = sorted(db["jobs"], key=lambda x: x.get("posted_at", ""), reverse=True)
    user_apps = [a["job_id"] for a in db["applications"] if a["student_id"] == session["user_id"]]
    return render_template("feed.html", user=user, jobs=jobs, user_apps=user_apps, all_users=db["users"])

@app.route("/profile")
@login_required
def profile():
    db = load_db()
    user = db["users"][session["user_id"]]
    user_apps = [a for a in db["applications"] if a["student_id"] == session["user_id"]]
    # Enrich with job info
    for app_item in user_apps:
        for job in db["jobs"]:
            if job["id"] == app_item["job_id"]:
                app_item["job_title"] = job["title"]
                app_item["company"] = job["company"]
                break
    return render_template("profile.html", user=user, applications=user_apps)

@app.route("/profile/edit", methods=["POST"])
@login_required
def edit_profile():
    db = load_db()
    uid = session["user_id"]
    user = db["users"][uid]
    user["name"] = request.form.get("name", user["name"]).strip()
    user["headline"] = request.form.get("headline", "").strip()
    user["bio"] = request.form.get("bio", "").strip()
    user["location"] = request.form.get("location", "").strip()
    user["education"] = request.form.get("education", "").strip()
    user["experience"] = request.form.get("experience", "").strip()
    skills_raw = request.form.get("skills", "")
    user["skills"] = [s.strip() for s in skills_raw.split(",") if s.strip()]
    if request.form.get("company"):
        user["company"] = request.form.get("company").strip()
    session["name"] = user["name"]
    save_db(db)
    flash("Profile updated!", "success")
    return redirect(url_for("profile"))

@app.route("/profile/<user_id>")
@login_required
def view_profile(user_id):
    db = load_db()
    target = db["users"].get(user_id)
    if not target:
        flash("User not found.", "error")
        return redirect(url_for("feed"))
    current = db["users"][session["user_id"]]
    is_connected = user_id in current.get("connections", [])
    posted_jobs = [j for j in db["jobs"] if j.get("recruiter_id") == user_id]
    return render_template("view_profile.html", target=target, current=current, is_connected=is_connected, posted_jobs=posted_jobs)

@app.route("/connect/<user_id>", methods=["POST"])
@login_required
def connect(user_id):
    db = load_db()
    uid = session["user_id"]
    if uid == user_id:
        return jsonify({"error": "Cannot connect with yourself"}), 400
    user = db["users"][uid]
    if "connections" not in user:
        user["connections"] = []
    if user_id in user["connections"]:
        user["connections"].remove(user_id)
        connected = False
    else:
        user["connections"].append(user_id)
        connected = True
    save_db(db)
    return jsonify({"connected": connected, "count": len(user["connections"])})

@app.route("/jobs")
@login_required
def jobs():
    db = load_db()
    user = db["users"][session["user_id"]]
    all_jobs = sorted(db["jobs"], key=lambda x: x.get("posted_at", ""), reverse=True)
    user_apps = [a["job_id"] for a in db["applications"] if a["student_id"] == session["user_id"]]
    search = request.args.get("q", "").lower()
    job_type = request.args.get("type", "")
    if search:
        all_jobs = [j for j in all_jobs if search in j["title"].lower() or search in j["company"].lower() or search in j.get("description","").lower()]
    if job_type:
        all_jobs = [j for j in all_jobs if j.get("job_type") == job_type]
    return render_template("jobs.html", user=user, jobs=all_jobs, user_apps=user_apps, search=search)

@app.route("/jobs/post", methods=["GET", "POST"])
@recruiter_required
def post_job():
    db = load_db()
    user = db["users"][session["user_id"]]
    if request.method == "POST":
        job_id = str(uuid.uuid4())
        skills_raw = request.form.get("skills_required", "")
        skills = [s.strip() for s in skills_raw.split(",") if s.strip()]
        job = {
            "id": job_id,
            "title": request.form.get("title", "").strip(),
            "company": request.form.get("company", user.get("company", "")).strip(),
            "location": request.form.get("location", "").strip(),
            "job_type": request.form.get("job_type", "Full-time"),
            "salary": request.form.get("salary", "").strip(),
            "description": request.form.get("description", "").strip(),
            "requirements": request.form.get("requirements", "").strip(),
            "skills_required": skills,
            "recruiter_id": session["user_id"],
            "recruiter_name": user["name"],
            "posted_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "applicants": 0,
            "status": "active"
        }
        db["jobs"].append(job)
        save_db(db)
        flash("Job posted successfully!", "success")
        return redirect(url_for("feed"))
    return render_template("post_job.html", user=user)

@app.route("/jobs/apply/<job_id>", methods=["POST"])
@login_required
def apply_job(job_id):
    db = load_db()
    uid = session["user_id"]
    user = db["users"][uid]
    if user.get("role") == "recruiter":
        return jsonify({"error": "Recruiters cannot apply for jobs"}), 400
    # Check already applied
    for app_item in db["applications"]:
        if app_item["student_id"] == uid and app_item["job_id"] == job_id:
            return jsonify({"error": "Already applied"}), 400
    # Find job
    job = next((j for j in db["jobs"] if j["id"] == job_id), None)
    if not job:
        return jsonify({"error": "Job not found"}), 404

    cover_letter = request.form.get("cover_letter", "")
    resume_text = ""

    if "resume" in request.files:
        file = request.files["resume"]
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(f"{uid}_{file.filename}")
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)
            try:
                with pdfplumber.open(filepath) as pdf:
                    for page in pdf.pages:
                        text = page.extract_text()
                        if text:
                            resume_text += text
            except:
                pass

    # AI score matching
    score = 0
    if resume_text and job.get("skills_required"):
        resume_lower = resume_text.lower()
        matched = [s for s in job["skills_required"] if s.lower() in resume_lower]
        score = int((len(matched) / len(job["skills_required"])) * 100) if job["skills_required"] else 50

    application = {
        "id": str(uuid.uuid4()),
        "student_id": uid,
        "student_name": user["name"],
        "job_id": job_id,
        "job_title": job["title"],
        "company": job["company"],
        "cover_letter": cover_letter,
        "resume_score": score,
        "status": "pending",
        "applied_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    db["applications"].append(application)
    # Update job applicant count
    for j in db["jobs"]:
        if j["id"] == job_id:
            j["applicants"] = j.get("applicants", 0) + 1
    save_db(db)
    return jsonify({"success": True, "score": score})

@app.route("/recruiter/dashboard")
@recruiter_required
def recruiter_dashboard():
    db = load_db()
    user = db["users"][session["user_id"]]
    my_jobs = [j for j in db["jobs"] if j.get("recruiter_id") == session["user_id"]]
    my_job_ids = [j["id"] for j in my_jobs]
    all_apps = [a for a in db["applications"] if a["job_id"] in my_job_ids]
    # Enrich apps with student info
    for app_item in all_apps:
        student = db["users"].get(app_item["student_id"], {})
        app_item["student_headline"] = student.get("headline", "")
        app_item["student_skills"] = student.get("skills", [])
    return render_template("recruiter_dashboard.html", user=user, jobs=my_jobs, applications=all_apps)

@app.route("/recruiter/application/<app_id>/status", methods=["POST"])
@recruiter_required
def update_application_status(app_id):
    db = load_db()
    status = request.form.get("status")
    for app_item in db["applications"]:
        if app_item["id"] == app_id:
            app_item["status"] = status
            break
    save_db(db)
    return redirect(url_for("recruiter_dashboard"))

@app.route("/api/analyze", methods=["POST"])
@login_required
def analyze():
    if "resume" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files["resume"]
    job_role = request.form.get("job_role")
    if not file or file.filename == "":
        return jsonify({"error": "No selected file"}), 400
    if job_role not in JOB_SKILLS:
        return jsonify({"error": "Invalid Job Role"}), 400
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], secure_filename(file.filename))
    file.save(filepath)
    resume_text = ""
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    resume_text += text
    except Exception as e:
        return jsonify({"error": f"Could not read PDF: {str(e)}"}), 400
    resume_text = resume_text.lower()
    required_skills = JOB_SKILLS[job_role]
    matched = [s for s in required_skills if s in resume_text]
    missing = [s for s in required_skills if s not in resume_text]
    score = int((len(matched) / len(required_skills)) * 100)
    grade = "Excellent" if score >= 80 else "Good" if score >= 60 else "Average" if score >= 40 else "Needs Work"
    grade_color = "#00ff88" if score >= 80 else "#00d4ff" if score >= 60 else "#ffaa00" if score >= 40 else "#ff4757"
    suggestions = [{"skill": s, "course": COURSE_SUGGESTIONS.get(s, f"Search {s} on Coursera")} for s in missing]
    return jsonify({"score": score, "grade": grade, "grade_color": grade_color, "matched": matched, "missing": missing, "suggestions": suggestions})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
