from datetime import datetime, timezone
from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for
)
from flask_login import login_required, current_user
from sqlalchemy import or_
from app.extensions import db
from app.models import Category, Quiz, Question, QuizAttempt, AttemptAnswer
import random
from app.services.achievements import award_achievements

quiz = Blueprint("quiz", __name__, url_prefix="/quizzes")

# =========================================
# QUIZ DISCOVERY
# =========================================
@quiz.route("/")
def browse():
    search_query = request.args.get("q", "").strip()
    category_slug = request.args.get("category", "").strip()
    difficulty = request.args.get("difficulty", "").strip().lower()
    quizzes_query = Quiz.query.filter_by(is_published=True)
    if search_query:
        search_term = f"%{search_query}%"
        quizzes_query = quizzes_query.filter(
            or_(
                Quiz.title.ilike(search_term),
                Quiz.description.ilike(search_term)
            )
        )

    if category_slug:
        quizzes_query = quizzes_query.join(
            Category,
            Quiz.category_id == Category.id
        ).filter(
            Category.slug == category_slug,
            Category.is_active.is_(True)
        )

    if difficulty in ("easy", "medium", "hard"):
        quizzes_query = quizzes_query.filter(Quiz.difficulty == difficulty)

    page = request.args.get("page", 1, type=int)
    quizzes = quizzes_query.order_by(
        Quiz.created_at.desc()
    ).paginate(
        page=page,
        per_page=9,
        error_out=False
    )

    categories = Category.query.filter_by(
        is_active=True
    ).order_by(Category.name.asc()).all()

    return render_template(
        "quiz/browse.html",
        quizzes=quizzes,
        categories=categories,
        search_query=search_query,
        selected_category=category_slug,
        selected_difficulty=difficulty
    )


# =========================================
# QUIZ DETAILS
# =========================================
@quiz.route("/<string:slug>")
def details(slug):
    selected_quiz = Quiz.query.filter_by(slug=slug, is_published=True).first_or_404()

    return render_template("quiz/details.html", quiz=selected_quiz)


def create_quiz_attempt(selected_quiz):
    questions = Question.query.filter_by(
        quiz_id=selected_quiz.id
    ).order_by(
        Question.order.asc(),
        Question.id.asc()
    ).all()

    if not questions:
        return None

    question_ids = [question.id for question in questions]
    if selected_quiz.randomize_questions:
        random.shuffle(question_ids)

    option_orders = {}
    for question in questions:
        available_options = [
            letter
            for letter, value in {
                "A": question.option_a,
                "B": question.option_b,
                "C": question.option_c,
                "D": question.option_d
            }.items()
            if value
        ]

        if selected_quiz.randomize_options:
            random.shuffle(available_options)
        option_orders[str(question.id)] = available_options

    attempt = QuizAttempt(
        user_id=current_user.id,
        quiz_id=selected_quiz.id,
        total_questions=len(questions),
        correct_answers=0,
        wrong_answers=0,
        score=0,
        percentage=0.0,
        status="in_progress",
        started_at=datetime.now(timezone.utc),
        question_order=question_ids,
        option_orders=option_orders
    )

    db.session.add(attempt)
    db.session.commit()

    return attempt


# =========================================
# BEGIN QUIZ (AFTER LOGIN)
# =========================================
@quiz.route("/<string:slug>/begin")
@login_required
def begin(slug):
    selected_quiz = Quiz.query.filter_by(
        slug=slug, 
        is_published=True
    ).first_or_404()

    attempt = create_quiz_attempt(selected_quiz)
    if not attempt:
        flash("The quiz doesn't have any questions yet.", "warning")
        return redirect(url_for("quiz.details", slug=slug))

    return redirect(url_for("quiz.take", attempt_id=attempt.id))


# =========================================
# START QUIZ
# =========================================
@quiz.route("/<string:slug>/start", methods=["POST"])
@login_required
def start(slug):
    selected_quiz = Quiz.query.filter_by(
        slug=slug,
        is_published=True
    ).first_or_404()

    questions = Question.query.filter_by(
        quiz_id=selected_quiz.id
    ).order_by(
        Question.order.asc(),
        Question.id.asc()
    ).all()

    if not questions:
        flash("The quiz doesn't have any questions yet.", "warning")
        return redirect(url_for("quiz.details", slug=slug))

    # Prepare the question sequence
    question_ids = [question.id for question in questions]
    if selected_quiz.randomize_questions:
        random.shuffle(question_ids)

    # Prepare the answer-option sequence for each question
    option_orders = {}
    for question in questions:
        available_options = [
            letter
            for letter, value in {
                "A": question.option_a,
                "B": question.option_b,
                "C": question.option_c,
                "D": question.option_d
            }.items()
            if value
        ]

        if selected_quiz.randomize_options:
            random.shuffle(available_options)

        option_orders[str(question.id)] = available_options

    # Create the attempt with its saved randomized sequences
    attempt = QuizAttempt(
        user_id=current_user.id,
        quiz_id=selected_quiz.id,
        total_questions=len(questions),
        correct_answers=0,
        wrong_answers=0,
        score=0,
        percentage=0.0,
        status="in_progress",
        started_at=datetime.now(timezone.utc),
        question_order=question_ids,
        option_orders=option_orders
    )

    db.session.add(attempt)
    db.session.commit()

    return redirect(url_for("quiz.take", attempt_id=attempt.id))


# =========================================
# TAKE QUIZ
# =========================================
@quiz.route("/attempt/<int:attempt_id>")
@login_required
def take(attempt_id):
    attempt = QuizAttempt.query.filter_by(
        id=attempt_id,
        user_id=current_user.id,
        status="in_progress"
    ).first_or_404()

    selected_quiz = Quiz.query.filter_by(
        id=attempt.quiz_id,
        is_published=True
    ).first_or_404()

    # Load all questions belonging to this quiz
    all_questions = Question.query.filter_by(quiz_id=selected_quiz.id).all()
    if not all_questions:
        flash("This quiz has no questions available.", "warning")
        return redirect(url_for("quiz.details", slug=selected_quiz.slug))

    # Restore the saved question order for this attempt
    question_map = {
        question.id: question 
        for question in all_questions
    }

    if attempt.question_order:
        questions = [
            question_map[question_id]
            for question_id in attempt.question_order
            if question_id in question_map
        ]

        # Include any questions added after this attempt was created
        ordered_ids = set(attempt.question_order)
        questions.extend(
            question for question in all_questions
            if question.id not in ordered_ids
        )
    else:
        # Fallback for attempts created before randomization was introduced
        questions = sorted(
            all_questions, 
            key=lambda question: (question.order or 0, question.id)
        )

    option_orders = attempt.option_orders or {}

    return render_template(
        "quiz/take.html",
        attempt=attempt,
        quiz=selected_quiz,
        questions=questions,
        option_orders=option_orders
    )


# =========================================
# SUBMIT QUIZ
# =========================================
@quiz.route("/attempt/<int:attempt_id>/submit", methods=["POST"])
@login_required
def submit(attempt_id):
    attempt = QuizAttempt.query.filter_by(
        id=attempt_id,
        user_id=current_user.id
    ).first_or_404()

    # Prevent an already completed attempt from being submitted again
    if attempt.status != "in_progress":
        return redirect(url_for("quiz.results", attempt_id=attempt.id))

    questions = Question.query.filter_by(
        quiz_id=attempt.quiz_id
    ).order_by(
        Question.order.asc(), 
        Question.id.asc()
    ).all()

    if not questions:
        abort(404)

    correct_answers = 0
    earned_points = 0
    maximum_points = 0

    for question in questions:
        question_points = question.points or 1
        maximum_points += question_points

        submitted_answer = request.form.get(f"answers[{question.id}]", "").strip().upper()

        valid_options = {
            "A": question.option_a,
            "B": question.option_b,
            "C": question.option_c,
            "D": question.option_d
        }

        # Only accept an option that actually exists in the question
        if (submitted_answer not in valid_options or not valid_options[submitted_answer]):
            submitted_answer = ""

        correct_answer = (question.correct_answer or "").strip().upper()
        is_correct = (bool(submitted_answer) and submitted_answer == correct_answer)
        points_earned = question_points if is_correct else 0

        if is_correct:
            correct_answers += 1
            earned_points += points_earned

        # Save the individual answer, including un-answered questions
        answer_record = AttemptAnswer(
            attempt_id=attempt.id,
            question_id=question.id,
            selected_answer=submitted_answer or None,
            is_correct=is_correct,
            points_earned=points_earned
        )

        db.session.add(answer_record)

    total_questions = len(questions)
    wrong_answers = total_questions - correct_answers
    percentage = 0

    if maximum_points > 0:
        percentage = round((earned_points / maximum_points) * 100, 2)

    # Calculate elapsed time using the server clock
    now = datetime.now(timezone.utc)
    started_at = attempt.started_at

    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)

    time_taken = max(0, int((now - started_at).total_seconds()))

    # Update the overall attempt sequence with the calculated results
    attempt.score = earned_points
    attempt.total_questions = total_questions
    attempt.correct_answers = correct_answers
    attempt.wrong_answers = wrong_answers
    attempt.percentage = percentage
    attempt.time_taken_seconds = time_taken
    attempt.completed_at = now
    attempt.status = "completed"

    try:
        newly_awarded = award_achievements(current_user, attempt)
        db.session.commit()

        for achievement in newly_awarded:
            flash(f"Achievement unlocked: {achievement.name}!", "success")
    except Exception:
        db.session.rollback()
        raise

    return redirect(url_for("quiz.results", attempt_id=attempt.id))


# =========================================
# QUIZ RESULTS
# =========================================
@quiz.route("/attempt/<int:attempt_id>/results")
@login_required
def results(attempt_id):
    attempt = QuizAttempt.query.filter_by(
        id=attempt_id,
        user_id=current_user.id
    ).first_or_404()

    if attempt.status == "in_progress":
        return redirect(url_for("quiz.take", attempt_id=attempt.id))

    return render_template("results/quiz-result.html",  attempt=attempt, quiz=attempt.quiz)
