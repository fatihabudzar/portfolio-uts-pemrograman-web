from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "ganti-secret-key-untuk-deploy")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///portfolio.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join("static", "uploads")
db = SQLAlchemy(app)

class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(120), nullable=False)
    about = db.Column(db.Text, nullable=False)
    email = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(120), default="Indonesia")
    photo = db.Column(db.String(200), default="")

class Skill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    level = db.Column(db.Integer, nullable=False, default=70)

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    tech = db.Column(db.String(200), default="")
    link = db.Column(db.String(250), default="")

class Education(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    school = db.Column(db.String(150), nullable=False)
    major = db.Column(db.String(120), nullable=False)
    year = db.Column(db.String(30), nullable=False)

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    profile = Profile.query.first()
    skills = Skill.query.order_by(Skill.id.desc()).all()
    projects = Project.query.order_by(Project.id.desc()).all()
    education = Education.query.order_by(Education.id.desc()).all()
    return render_template("index.html", profile=profile, skills=skills,
                           projects=projects, education=education)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        # Akun demo: admin / admin123. Ganti sebelum website dipublikasikan.
        if username == "admin" and password == "admin123":
            session["admin"] = True
            return redirect(url_for("dashboard"))
        flash("Username atau password salah.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/admin")
@admin_required
def dashboard():
    return render_template("admin.html",
        profile=Profile.query.first(),
        skills=Skill.query.order_by(Skill.id.desc()).all(),
        projects=Project.query.order_by(Project.id.desc()).all(),
        education=Education.query.order_by(Education.id.desc()).all())

@app.route("/admin/profile", methods=["POST"])
@admin_required
def save_profile():
    profile = Profile.query.first()
    if not profile:
        profile = Profile()
        db.session.add(profile)
    profile.name = request.form.get("name", "").strip()
    profile.role = request.form.get("role", "").strip()
    profile.about = request.form.get("about", "").strip()
    profile.email = request.form.get("email", "").strip()
    profile.location = request.form.get("location", "").strip()
    if not all([profile.name, profile.role, profile.about, profile.email]):
        flash("Nama, profesi, deskripsi, dan email wajib diisi.", "error")
        return redirect(url_for("dashboard"))
    photo = request.files.get("photo")
    if photo and photo.filename:
        filename = secure_filename(photo.filename)
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        photo.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
        profile.photo = filename
    db.session.commit()
    flash("Profil berhasil diperbarui.", "success")
    return redirect(url_for("dashboard"))

@app.route("/admin/skill/add", methods=["POST"])
@admin_required
def add_skill():
    name = request.form.get("name", "").strip()
    try:
        level = int(request.form.get("level", 70))
    except ValueError:
        level = 70
    if name and 1 <= level <= 100:
        db.session.add(Skill(name=name, level=level))
        db.session.commit()
        flash("Skill berhasil ditambahkan.", "success")
    else:
        flash("Nama skill wajib diisi dan level harus 1–100.", "error")
    return redirect(url_for("dashboard"))

@app.route("/admin/skill/<int:item_id>/delete", methods=["POST"])
@admin_required
def delete_skill(item_id):
    item = db.session.get(Skill, item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/admin/project/add", methods=["POST"])
@admin_required
def add_project():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if title and description:
        db.session.add(Project(title=title, description=description,
            tech=request.form.get("tech", "").strip(),
            link=request.form.get("link", "").strip()))
        db.session.commit()
        flash("Proyek berhasil ditambahkan.", "success")
    else:
        flash("Judul dan deskripsi proyek wajib diisi.", "error")
    return redirect(url_for("dashboard"))

@app.route("/admin/project/<int:item_id>/edit", methods=["POST"])
@admin_required
def edit_project(item_id):
    item = db.session.get(Project, item_id)
    if item:
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        if title and description:
            item.title, item.description = title, description
            item.tech = request.form.get("tech", "").strip()
            item.link = request.form.get("link", "").strip()
            db.session.commit()
            flash("Proyek berhasil diperbarui.", "success")
        else:
            flash("Judul dan deskripsi tidak boleh kosong.", "error")
    return redirect(url_for("dashboard"))

@app.route("/admin/project/<int:item_id>/delete", methods=["POST"])
@admin_required
def delete_project(item_id):
    item = db.session.get(Project, item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/admin/education/add", methods=["POST"])
@admin_required
def add_education():
    school = request.form.get("school", "").strip()
    major = request.form.get("major", "").strip()
    year = request.form.get("year", "").strip()
    if school and major and year:
        db.session.add(Education(school=school, major=major, year=year))
        db.session.commit()
        flash("Pendidikan berhasil ditambahkan.", "success")
    else:
        flash("Semua kolom pendidikan wajib diisi.", "error")
    return redirect(url_for("dashboard"))

@app.route("/admin/education/<int:item_id>/delete", methods=["POST"])
@admin_required
def delete_education(item_id):
    item = db.session.get(Education, item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
    return redirect(url_for("dashboard"))

with app.app_context():
    db.create_all()
    if not Profile.query.first():
        db.session.add(Profile(
            name="Fatih",
            role="Informatics Student & Web Developer",
            about="Saya adalah mahasiswa Informatika yang tertarik pada pengembangan website, teknologi, dan pemecahan masalah melalui kode. Saya senang mempelajari hal baru dan membangun karya digital yang bermanfaat.",
            email="hello@example.com",
            location="Yogyakarta, Indonesia"
        ))
        db.session.add_all([
            Skill(name="HTML & CSS", level=85),
            Skill(name="Python", level=75),
            Skill(name="JavaScript", level=65),
            Skill(name="UI Design", level=70)
        ])
        db.session.add_all([
            Project(title="Personal Portfolio", description="Website personal untuk memperkenalkan profil, kemampuan, dan karya.", tech="HTML • CSS • Flask", link="#"),
            Project(title="Student Data App", description="Aplikasi sederhana untuk mengelola data mahasiswa dengan fitur CRUD.", tech="Python • SQLite", link="#"),
            Project(title="Landing Page", description="Halaman promosi responsif dengan tampilan modern dan navigasi sederhana.", tech="HTML • CSS • JavaScript", link="#")
        ])
        db.session.add(Education(school="Universitas / Kampus Anda", major="S1 Informatika", year="2026 – Sekarang"))
        db.session.commit()

if __name__ == "__main__":
    app.run(debug=True)
