from datetime import datetime, timezone, timedelta
from app.extensions import db
from app.models import (
    Achievement,
    UserAchievement,
    QuizAttempt,
)


def award_achievements(user, attempt):
    """
    Check & award achievements after a learner completes a quiz.

    The caller should commit the transaction after this function succeeds.
    """

    if attempt.status != "completed":
        return []

    completed_attempts = QuizAttempt.query.filter_by(
        user_id=user.id,
        status="completed"
    ).all()
    total_completed = len(completed_attempts)

    # Achievements already unlocked by this learner
    unlocked_ids = {
        item.achievement_id for item in user.achievements
    }

    # Collect achievement slugs earned from this submission
    earned_slugs = set()

    # 1. First Steps
    if total_completed >= 1:
        earned_slugs.add("first-steps")

    # 2. Getting Started
    if total_completed >= 5:
        earned_slugs.add("getting-started")

    # 3. Quiz Explorer
    if total_completed >= 10:
        earned_slugs.add("quiz-explorer")

    # 4. Dedicated Learner
    if total_completed >= 25:
        earned_slugs.add("dedicated-learner")

    # 5. Master Learner
    if total_completed >= 50:
        earned_slugs.add("master-learner")

    # 6. Perfect Score
    if attempt.percentage == 100:
        earned_slugs.add("perfect-score")

    # 7. High Achiever
    if attempt.percentage >= 90:
        earned_slugs.add("high-achiever")

    # 8. Consistent Performer
    high_performance_attempts = sum(
        1 for item in completed_attempts
        if item.percentage >= 80
    )

    if high_performance_attempts >= 5:
        earned_slugs.add("consistent-performer")

    # 9. Knowledge Seeker
    completed_quiz_ids = {
        item.quiz_id for item in completed_attempts
    }

    from app.models import Quiz

    completed_quizzes = Quiz.query.filter(
        Quiz.id.in_(completed_quiz_ids)
    ).all() if completed_quiz_ids else []

    category_ids = {
        quiz.category_id
        for quiz in completed_quizzes
        if quiz.category_id is not None
    }

    if len(category_ids) >= 5:
        earned_slugs.add("knowledge-seeker")

    # 10. Unstoppable
    now = datetime.now(timezone.utc)
    today_start = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )
    tomorrow_start = today_start + timedelta(days=1)
    completed_today = QuizAttempt.query.filter(
        QuizAttempt.user_id == user.id,
        QuizAttempt.status == "completed",
        QuizAttempt.completed_at >= today_start,
        QuizAttempt.completed_at < tomorrow_start
    ).count()

    if completed_today >= 3:
        earned_slugs.add("unstoppable")

    # Retrieve only newly earned achievements
    new_achievements = Achievement.query.filter(
        Achievement.slug.in_(earned_slugs)
    ).all()

    awarded = []

    for achievement in new_achievements:
        if achievement.id in unlocked_ids:
            continue

        db.session.add(
            UserAchievement(
                user_id=user.id,
                achievement_id=achievement.id
            )
        )

        awarded.append(achievement)

    return awarded
