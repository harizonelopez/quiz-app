from datetime import datetime, timezone
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    send_file
)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.extensions import db
from app.models import Category, QuizAttempt, Achievement
from app.forms.auth import ProfileEditForm
from app.services.report_service import generate_learner_report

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


@player.route("/achievements")
@login_required
def achievements():
    all_achievements = Achievement.query.order_by(
        Achievement.category.asc(),
        Achievement.id.asc()
    ).all()

    completed_attempts = QuizAttempt.query.filter_by(
        user_id=current_user.id,
        status="completed"
    ).all()

    unlocked = {
        item.achievement_id: item.unlocked_at
        for item in current_user.achievements
    }

    total_completed = len(completed_attempts)
    high_performance = sum(
        1 for attempt in completed_attempts
        if attempt.percentage >= 80
    )

    completed_categories = {
        attempt.quiz.category_id
        for attempt in completed_attempts
        if attempt.quiz
    }

    today = datetime.now(timezone.utc).date()
    completed_today = sum(
        1 for attempt in completed_attempts
        if attempt.completed_at and attempt.completed_at.date() == today
    )

    progress = {
        "first-steps": (total_completed, 1),
        "getting-started": (total_completed, 5),
        "quiz-explorer": (total_completed, 10),
        "dedicated-learner": (total_completed, 25),
        "perfect-score": (
            int(any(a.percentage == 100 for a in completed_attempts)), 1
        ),
        "high-achiever": (
            int(any(a.percentage >= 90 for a in completed_attempts)), 1
        ),
        "consistent-performer": (high_performance, 5),
        "knowledge-seeker": (len(completed_categories), 5),
        "unstoppable": (completed_today, 3),
        "master-learner": (total_completed, 50)
    }

    achievement_progress = {}
    for achievement in all_achievements:
        current, target = progress.get(achievement.slug, (0, 1))
        percentage = min(100, int((current / target) * 100))

        achievement_progress[achievement.id] = {
            "current": min(current, target),
            "target": target,
            "percentage": percentage,
            "unlocked": achievement.id in unlocked,
            "unlocked_at": unlocked.get(achievement.id)
        }

    unlocked_count = len(unlocked)
    total_count = len(all_achievements)

    completion_percentage = (
        round((unlocked_count / total_count) * 100)
        if total_count else 0
    )

    return render_template(
        "player/achievements.html",
        achievements=all_achievements,
        achievement_progress=achievement_progress,
        unlocked_count=unlocked_count,
        total_count=total_count,
        completion_percentage=completion_percentage
    )


@player.route("/report/download")
@login_required
def download_report():
    attempts = (
        QuizAttempt.query
        .filter_by(
            user_id=current_user.id,
            status="completed"
        )
        .order_by(
            QuizAttempt.completed_at.desc(),
            QuizAttempt.started_at.desc()
        )
        .all()
    )

    pdf_buffer = generate_learner_report(
        current_user, attempts
    )

    safe_username = secure_filename(current_user.username) or "learner"

    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"quizverse_report_{safe_username}.pdf"
    )

