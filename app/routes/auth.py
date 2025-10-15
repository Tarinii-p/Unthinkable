from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models.user import User
from app.init import db
import re
from werkzeug.urls import url_parse

auth_bp = Blueprint("auth", __name__)

def validate_email(email):
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email)

def validate_password(pw):
    return len(pw) >= 6

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        email = request.form.get("email").strip().lower()
        password = request.form.get("password")
        fname = request.form.get("first_name").strip()
        lname = request.form.get("last_name").strip()
        if not email or not validate_email(email):
            flash("Valid email required", "danger")
        elif not password or not validate_password(password):
            flash("Password must be at least 6 characters", "danger")
        elif User.query.filter_by(email=email).first():
            flash("Email already registered", "danger")
        else:
            user = User(email=email, first_name=fname or None, last_name=lname or None)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful, please login", "success")
            return redirect(url_for("auth.login"))
    return render_template("auth/register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        email = request.form.get("email").strip().lower()
        password = request.form.get("password")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get("next")
            if not next_page or url_parse(next_page).netloc != "":
                next_page = url_for("index")
            flash(f"Welcome back, {user.get_full_name()}!", "success")
            return redirect(next_page)
        else:
            flash("Invalid credentials", "danger")
    return render_template("auth/login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully", "info")
    return redirect(url_for("index"))

@auth_bp.route("/profile")
@login_required
def profile():
    from app.models.consultation import Consultation
    consult_count = Consultation.query.filter_by(user_id=current_user.id).count()
    return render_template("auth/profile.html", consultation_count=consult_count)
