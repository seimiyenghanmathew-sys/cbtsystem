import os

port = int(os.environ.get("PORT", 10000))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=port)
import os

basedir = os.path.abspath(os.path.dirname(__file__))

app.config['UPLOAD_FOLDER'] = os.path.join(basedir, 'static/receipts')
import os
import random
import string
from flask import Flask, render_template, request, redirect, flash, session, url_for
from flask_sqlalchemy import SQLAlchemy

# ==========================
# APP SETUP (TOP)
# ==========================
app = Flask(__name__)
app.secret_key = "cbt_secret_key"

# Static upload folder
app.config['UPLOAD_FOLDER'] = 'static/receipts'

# Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cbt.db'
db = SQLAlchemy(app)

# Ensure upload folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# ==========================
# DATABASE MODELS
# ==========================
class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(200))
    age = db.Column(db.String(10))
    email = db.Column(db.String(200))
    phone = db.Column(db.String(50))
    reg_number = db.Column(db.String(50))
    receipt = db.Column(db.String(200))
    payment_status = db.Column(db.String(20), default="Pending")
    login_code = db.Column(db.String(10))
    exam_taken = db.Column(db.Boolean, default=False)
    subjects = db.Column(db.String(200))  # "Math,Physics,Chemistry"

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    subject = db.Column(db.String(100))
    question = db.Column(db.Text)
    option_a = db.Column(db.String(200))
    option_b = db.Column(db.String(200))
    option_c = db.Column(db.String(200))
    option_d = db.Column(db.String(200))
    correct_answer = db.Column(db.String(1))

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reg_number = db.Column(db.String(50))
    score = db.Column(db.Integer)

# ==========================
# HELPER FUNCTIONS
# ==========================
def generate_reg():
    return "CANDMOCK" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

def generate_login():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

# ==========================
# ROUTES
# ==========================

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["admin"] = True
            return redirect("/admin/dashboard")
        else:
            flash("Invalid admin login")

    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect("/admin")

    candidates = Candidate.query.all()
    return render_template("admin_dashboard.html", candidates=candidates)

@app.route("/approve/<int:id>")
def approve(id):
    if not session.get("admin"):
        return redirect("/admin")

    candidate = Candidate.query.get(id)

    candidate.payment_status = "Approved"
    candidate.login_code = generate_login()

    db.session.commit()

    flash("Candidate approved and login code generated")
    return redirect("/admin/dashboard")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect("/admin")

# --------------------------
# REGISTER
# --------------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    subjects_list = [
        "Mathematics","Physics","Chemistry","Biology","Economics",
        "Government","Literature","History","Geography","Agriculture",
        "Computer Science","Accounting","Commerce","Civic Education","Marketing",
        "Fine Arts","Music","French","Igbo","Yoruba",
        "Christian Studies","Islamic Studies","Further Maths","Data Processing","Insurance"
    ]

    if request.method == "POST":
        fullname = request.form["fullname"]
        age = request.form["age"]
        email = request.form["email"]
        phone = request.form["phone"]

        # Get selected subjects
        subjects = request.form.getlist("subjects")

        if len(subjects) != 3:
            flash("Select exactly 3 subjects")
            return redirect("/register")

        # Upload receipt
        receipt = request.files["receipt"]
        filename = receipt.filename
        receipt.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        reg = generate_reg()

        new_candidate = Candidate(
            fullname=fullname,
            age=age,
            email=email,
            phone=phone,
            reg_number=reg,
            receipt=filename,
            subjects=",".join(subjects)
        )

        db.session.add(new_candidate)
        db.session.commit()

        return render_template("success.html", reg=reg)

    return render_template("register.html", subjects=subjects_list)


# --------------------------
# LOGIN
# --------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        reg = request.form["reg_number"]
        code = request.form["login_code"]

        candidate = Candidate.query.filter_by(
            reg_number=reg,
            login_code=code,
            payment_status="Approved"
        ).first()

        if candidate:
            session["candidate"] = reg
            return redirect("/instruction")
        else:
            flash("Invalid login")

    return render_template("login.html")


# --------------------------
# INSTRUCTION
# --------------------------
@app.route("/instruction")
def instruction():
    reg = session.get("candidate")
    candidate = Candidate.query.filter_by(reg_number=reg).first()
    return render_template("instruction.html", candidate=candidate)


# --------------------------
# EXAM (IMPORTANT FIX)
# --------------------------
@app.route("/exam")
def exam():
    reg = session.get("candidate")
    candidate = Candidate.query.filter_by(reg_number=reg).first()

    if candidate.exam_taken:
        flash("You already wrote the exam")
        return redirect("/")

    selected_subjects = candidate.subjects.split(",")
    subjects = ["English"] + selected_subjects

    questions_for_exam = {}

    for subject in subjects:
        if subject == "English":
            questions_for_exam[subject] = Question.query.filter_by(subject="English").limit(60).all()
        else:
            questions_for_exam[subject] = Question.query.filter_by(subject=subject).limit(40).all()

    return render_template("exam.html", questions_for_exam=questions_for_exam)


# --------------------------
# SUBMIT EXAM (FIXED)
# --------------------------
@app.route("/submit_exam", methods=["POST"])
def submit_exam():
    reg = session.get("candidate")
    candidate = Candidate.query.filter_by(reg_number=reg).first()

    selected_subjects = candidate.subjects.split(",")
    subjects = ["English"] + selected_subjects

    questions = []
    for subject in subjects:
        if subject == "English":
            questions += Question.query.filter_by(subject="English").limit(60).all()
        else:
            questions += Question.query.filter_by(subject=subject).limit(40).all()

    score = 0

    for q in questions:
        ans = request.form.get(str(q.id))
        if ans == q.correct_answer:
            score += 1

    score = int((score / len(questions)) * 400)

    result = Result(reg_number=reg, score=score)
    db.session.add(result)

    candidate.exam_taken = True
    db.session.commit()

    return render_template("result.html", score=score)


# ==========================
# RUN APP
# ==========================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=10000)