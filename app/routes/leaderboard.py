from flask import Blueprint, render_template
from flask_login import current_user
from app.models import User, QuizAttempt

leaderboard = Blueprint("leaderboard", __name__, url_prefix="/leaderboard")

@leaderboard.route("/")
def index():
    players = (User.query.filter_by(is_active=True, role="player").all())
    rankings = []

    for player in players:
        attempts = QuizAttempt.query.filter_by(
            user_id=player.id,
            status="completed"
        ).all()

        if not attempts:
            continue

        total_attempts = len(attempts)
        average_score = sum(attempt.percentage for attempt in attempts) / total_attempts

        rankings.append({
            "player": player,
            "total_attempts": total_attempts,
            "average_score": round(average_score, 1),
            "best_score": round(
                max(attempt.percentage for attempt in attempts), 1
            )
        })

    rankings.sort(
        key=lambda item: (
            item["average_score"],
            item["total_attempts"]
        ),
        reverse=True
    )

    for position, item in enumerate(rankings, start=1):
        item["position"] = position

    current_player = next(
        (
            item for item in rankings
            if current_user.is_authenticated
            and item["player"].id == current_user.id
        ),
        None
    )

    return render_template(
        "leaderboard/index.html",
        rankings=rankings,
        current_player=current_player
    )
