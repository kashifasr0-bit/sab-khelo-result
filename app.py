
import os
import secrets
from datetime import datetime, timezone
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Security settings
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "")

# Database settings
database_url = os.environ.get("DATABASE_URL", "sqlite:///results.db")

if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://", "postgresql+psycopg://", 1
    )
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace(
        "postgresql://", "postgresql+psycopg://", 1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Result database table
class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.Integer, nullable=False)
    note = db.Column(db.String(120), nullable=True)
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )


# Create database tables
with app.app_context():
    db.create_all()


# Admin login protection
def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper


# Public homepage
@app.route("/")
def home():
    latest = Result.query.order_by(
        Result.created_at.desc(),
        Result.id.desc()
    ).first()

    history = Result.query.order_by(
        Result.created_at.desc(),
        Result.id.desc()
    ).limit(50).all()

    return render_template(
        "index.html",
        latest=latest,
        history=history
    )


# Admin login
@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password", "")
        admin_password = os.environ.get("ADMIN_PASSWORD", "")

        if (
            admin_password
            and secrets.compare_digest(password, admin_password)
        ):
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))

        flash("पासवर्ड सही नहीं है।")

    return render_template("login.html")


# Admin logout
@app.route("/admin/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# Admin dashboard
@app.route("/admin")
@admin_required
def admin():
    results = Result.query.order_by(
        Result.created_at.desc(),
        Result.id.desc()
    ).limit(100).all()

    return render_template(
        "admin.html",
        results=results
    )


# Add new result
@app.route("/admin/add", methods=["POST"])
@admin_required
def add_result():
    raw_number = request.form.get("number", "")
    note = request.form.get("note", "").strip()[:120]

    if raw_number not in [str(n) for n in range(10)]:
        flash("कृपया 0 से 9 के बीच एक नंबर चुनें।")
        return redirect(url_for("admin"))

    result = Result(
        number=int(raw_number),
        note=note or None
    )

    db.session.add(result)
    db.session.commit()

    flash("रिजल्ट सफलतापूर्वक वेबसाइट पर प्रकाशित हो गया।")
    return redirect(url_for("admin"))


# Delete result
@app.route("/admin/delete/<int:result_id>", methods=["POST"])
@admin_required
def delete_result(result_id):
    result = db.session.get(Result, result_id)

    if result:
        db.session.delete(result)
        db.session.commit()
        flash("रिजल्ट हटा दिया गया।")

    return redirect(url_for("admin"))


# Start application
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
    
