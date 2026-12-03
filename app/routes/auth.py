from datetime import datetime, timezone
from urllib.parse import urljoin, urlsplit
from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
    session
)
from flask_login import login_user, logout_user, current_user
from app.extensions import db
from app.forms.auth import (
    RegistrationForm,
    LoginForm,
    ForgotPasswordForm,
    ResetPasswordForm
)
from app.models import User

auth = Blueprint("auth", __name__, url_prefix="/auth")


def is_safe_redirect(target):
    if not target:
        return False

    ref_url = urlsplit(request.host_url)
    test_url = urlsplit(urljoin(request.host_url, target))

    return (test_url.scheme in ("http", "https") and test_url.netloc == ref_url.netloc)


def get_redirect_target():
    next_page = request.args.get("next") or request.form.get("next")
    if is_safe_redirect(next_page):
        return next_page

    return url_for("main.index")


@auth.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(get_redirect_target())

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower()
        )

        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        login_user(user)

        user.last_login_at = datetime.now(timezone.utc)
        db.session.commit()

        flash(f"Welcome to QuizVerse, {user.username}!", "success")
        return redirect(get_redirect_target())

    return render_template("auth/register.html", form=form)


@auth.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        next_page = request.args.get("next")

        if is_safe_redirect(next_page):
            return redirect(next_page)

        if current_user.role == "admin":
            return redirect(url_for("admin.dashboard"))

        return redirect(url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()

        if user and user.is_active and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)

            user.last_login_at = datetime.now(timezone.utc)
            db.session.commit()

            flash(f"Welcome back, {user.username}!", "success")

            next_page = request.args.get("next") or request.form.get("next")

            if is_safe_redirect(next_page):
                return redirect(next_page)

            if user.role == "admin":
                return redirect(url_for("admin.dashboard"))

            return redirect(url_for("main.index"))

        flash("Invalid details.", "danger")

    return render_template("auth/login.html", form=form)


@auth.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    user_id = session.get("password_reset_user_id")
    reset_time = session.get("password_reset_at")

    # Check whether the verification session is still valid
    if user_id and reset_time:
        current_time = datetime.now(timezone.utc).timestamp()

        if current_time - reset_time > 600:
            session.pop("password_reset_user_id", None)
            session.pop("password_reset_at", None)

            flash("Verification session expired. Verify account again.", "warning")
            user_id = None

    # Stage 2: Password reset
    if user_id:
        user = db.session.get(User, user_id)
        if not user or not user.is_active:
            session.pop("password_reset_user_id", None)
            session.pop("password_reset_at", None)

            flash("Account couldn't be verified.", "danger")
            return redirect(url_for("auth.forgot_password"))

        form = ResetPasswordForm()
        if form.validate_on_submit():
            user.set_password(form.password.data)
            db.session.commit()

            session.pop("password_reset_user_id", None)
            session.pop("password_reset_at", None)

            flash("Password updated. You can now sign in.", "success")

            return redirect(url_for("auth.login"))

        return render_template("auth/forgot-password.html", form=form, reset_stage=True)

    # Stage 1: Account verification
    form = ForgotPasswordForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        username = form.username.data.strip()

        user = User.query.filter_by(
            email=email,
            username=username
        ).first()

        if user and user.is_active:
            session["password_reset_user_id"] = user.id
            session["password_reset_at"] = datetime.now(timezone.utc).timestamp()

            return redirect(url_for("auth.forgot_password"))

        flash("The email address & username don't match an active account.", "danger")

    return render_template("auth/forgot-password.html", form=form, reset_stage=False)


@auth.route("/logout", methods=["POST"])
def logout():
    if current_user.is_authenticated:
        logout_user()

    return redirect(url_for("main.index"))
