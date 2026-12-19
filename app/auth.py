import re
from urllib.parse import urljoin, urlparse

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from .models import User, db

auth_bp = Blueprint("auth", __name__)
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def safe_next_url(target):
    if not target:
        return None
    ref = urlparse(request.host_url)
    test = urlparse(urljoin(request.host_url, target))
    return target if test.scheme in ("http", "https") and test.netloc == ref.netloc else None


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("tasks.list_tasks"))
    error = None
    email = ""
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        confirm = request.form.get("confirm_password") or ""
        if len(email) > 254 or not EMAIL_RE.fullmatch(email):
            error = "Enter a valid email address."
        elif len(password) < 12 or len(password) > 128:
            error = "Password must be between 12 and 128 characters."
        elif password != confirm:
            error = "Passwords do not match."
        elif db.session.execute(select(User.id).where(User.email == email)).first():
            error = "An account with this email already exists. Please log in."
        else:
            user = User(email=email)
            user.set_password(password)
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                error = "An account with this email already exists. Please log in."
            else:
                login_user(user, remember=False, fresh=True)
                return redirect(url_for("tasks.list_tasks"))
    return render_template("auth/signup.html", error=error, email=email)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("tasks.list_tasks"))
    error = None
    email = ""
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        user = db.session.execute(select(User).where(User.email == email)).scalar_one_or_none()
        if user is None or not user.check_password(password):
            error = "Invalid email or password."
        else:
            login_user(user, remember=False, fresh=True)
            return redirect(safe_next_url(request.args.get("next")) or url_for("tasks.list_tasks"))
    return render_template("auth/login.html", error=error, email=email)


@auth_bp.post("/logout")
def logout():
    if current_user.is_authenticated:
        logout_user()
    return redirect(url_for("auth.login"))
