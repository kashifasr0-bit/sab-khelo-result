import os
from datetime import datetime, timezone
from urllib.parse import urlparse

from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-before-deploying")

database_url = os.environ.get("DATABASE_URL", "sqlite:///results.db")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, nullable=False)
    note = db.Column(db.String(120), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

with app.app_context():
    db.create_all()

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    latest = Result.query.order_by(Result.created_at.desc(), Result.id.desc()).first()
    history = Result.query.order_by(Result.created_at.desc(), Result.id.desc()).limit(50).all()
    return render_template("index.html", latest=latest, history=history)

@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        stored_hash = os.environ.get("ADMIN_PASSWORD_HASH", "")
        if stored_hash and check_password_hash(stored_hash, password):
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))
        flash("पासवर्ड सही नहीं है।")
    return render_template("login.html")

@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/admin")
@admin_required
def admin():
    results = Result.query.order_by(Result.created_at.desc(), Result.id.desc()).limit(100).all()
    return render_template("admin.html", results=results)

@app.route("/admin/add", methods=["POST"])
@admin_required
def add_result():
    raw_number = request.form.get("number", "")
    note = request.form.get("note", "").strip()[:120]
    if raw_number not in [str(n) for n in range(10)]:
        flash("कृपया 0 से 9 के बीच एक नंबर चुनें।")
        return redirect(url_for("admin"))
    result = Result(number=int(raw_number), note=note or None)
    db.session.add(result)
    db.session.commit()
    flash("रिजल्ट सफलतापूर्वक वेबसाइट पर प्रकाशित हो गया।")
    return redirect(url_for("admin"))

@app.route("/admin/delete/<int:result_id>", methods=["POST"])
@admin_required
def delete_result(result_id):
    result = db.session.get(Result, result_id)
    if result:
        db.session.delete(result)
        db.session.commit()
        flash("रिजल्ट हटा दिया गया।")
    return redirect(url_for("admin"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
