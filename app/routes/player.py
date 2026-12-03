from app.extensions import db
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import Category, QuizAttempt, Achievement
from app.forms.auth import ProfileEditForm

player = Blueprint("player", __name__, url_prefix="/player")


@player.route("/dashboard")
@login_required
def dashboard():
    categories = (
        Category.query
        .filter_by(is_active=True)
        .order_by(Category.name.asc())
        .all()
    )

    attempts = QuizAttempt.query.filter_by(user_id=current_user.id)
    total_attempts = attempts.count()

    recent_attempts = (
        attempts
        .order_by(QuizAttempt.started_at.desc())
        .limit(5)
        .all()
    )

    average_score = 0
    if total_attempts:
        average_score = round(
            attempts.with_entities(
                db.func.avg(QuizAttempt.percentage)
            ).scalar() or 0, 1
        )

    unlocked_achievements = [
        item.achievement for item in current_user.achievements
    ]
    total_achievements = Achievement.query.count()

    return render_template(
        "player/dashboard.html",
        categories=categories,
        total_attempts=total_attempts,
        recent_attempts=recent_attempts,
        average_score=average_score,
        unlocked_achievements=unlocked_achievements,
        total_achievements=total_achievements
    )


@player.route("/profile", methods=["GET", "POST"])
@login_required
def edit_profile():
    form = ProfileEditForm()

    if form.validate_on_submit():
        current_user.username = form.username.data.strip()
        current_user.email = form.email.data.strip().lower()

        if form.new_password.data:
            current_user.set_password(form.new_password.data)

        db.session.commit()

        flash("Profile updated", "success")
        return redirect(url_for("player.edit_profile"))

    if not form.is_submitted():
        form.username.data = current_user.username
        form.email.data = current_user.email

    return render_template("player/profile.html", form=form)

