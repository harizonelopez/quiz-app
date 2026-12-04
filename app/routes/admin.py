from flask import (
    Blueprint,
    abort,
    redirect,
    request,
    url_for,
    render_template,
    send_file
)
from flask_login import current_user
from app.models import (
    User,
    Quiz,
    Category,
    QuizAttempt,
    Question,
    AttemptAnswer,
    Achievement,
    UserAchievement
)
from datetime import datetime
import re
from flask import flash
from sqlalchemy import func, or_
from app.extensions import db
from app.forms.admin import CategoryForm, LearnerEditForm
from app.forms.quiz import QuizForm, QuestionForm
from werkzeug.utils import secure_filename
from app.services.report_service import generate_learner_report


admin = Blueprint("admin", __name__, url_prefix="/admin")

@admin.before_request
def protect_admin():
    if not current_user.is_authenticated:
        return redirect(url_for("auth.login", next=request.url))
    if current_user.role != "admin":
        abort(403)


@admin.route("/")
def dashboard():
    # Learner statistics
    total_users = User.query.filter_by(role="player").count()
    active_users = User.query.filter_by(role="player", is_active=True).count()
    inactive_users = User.query.filter_by(role="player", is_active=False).count()

    # Quiz statistics
    total_quizzes = Quiz.query.count()
    published_quizzes = Quiz.query.filter_by(is_published=True).count()
    draft_quizzes = Quiz.query.filter_by(is_published=False).count()

    # Category & question statistics
    total_categories = Category.query.count()
    active_categories = Category.query.filter_by(is_active=True).count()
    total_questions = Question.query.count()

    # Attempt statistics
    total_attempts = QuizAttempt.query.count()
    completed_attempts = QuizAttempt.query.filter_by(status="completed").count()
    in_progress_attempts = QuizAttempt.query.filter_by(status="in_progress").count()

    # Achievement statistics
    total_achievements = Achievement.query.count()

    unlocked_achievements = (
        UserAchievement.query
        .join(User, User.id == UserAchievement.user_id)
        .filter(User.role == "player")
        .count()
    )

    learners_with_achievements = (
        db.session.query(func.count(func.distinct(UserAchievement.user_id)))
        .join(User, User.id == UserAchievement.user_id)
        .filter(User.role == "player")
        .scalar()
    ) or 0

    # Performance statistics
    completed_records = QuizAttempt.query.filter_by(status="completed").all()
    average_score = 0
    passed_attempts = 0
    failed_attempts = 0

    if completed_records:
        average_score = round(
            sum(attempt.percentage for attempt in completed_records) / len(completed_records), 1
        )

        for attempt in completed_records:
            if attempt.percentage >= attempt.quiz.passing_score:
                passed_attempts += 1
            else:
                failed_attempts += 1

    pass_rate = round(
        (passed_attempts / completed_attempts) * 100, 1
    ) if completed_attempts else 0

    # Recent activity
    recent_attempts = QuizAttempt.query.order_by(
        QuizAttempt.started_at.desc()
    ).limit(8).all()

    return render_template(
        "admin/dashboard.html",
        now=datetime.now(),
        total_users=total_users,
        active_users=active_users,
        inactive_users=inactive_users,
        total_quizzes=total_quizzes,
        published_quizzes=published_quizzes,
        draft_quizzes=draft_quizzes,
        total_categories=total_categories,
        active_categories=active_categories,
        total_questions=total_questions,
        total_attempts=total_attempts,
        completed_attempts=completed_attempts,
        in_progress_attempts=in_progress_attempts,
        total_achievements=total_achievements,
        unlocked_achievements=unlocked_achievements,
        learners_with_achievements=learners_with_achievements,
        average_score=average_score,
        passed_attempts=passed_attempts,
        failed_attempts=failed_attempts,
        pass_rate=pass_rate,
        recent_attempts=recent_attempts
    )


# =========================================
# LEARNER MANAGEMENT
# =========================================
@admin.route("/learners")
def learners():
    search = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "all")

    learner_query = User.query.filter_by(role="player")

    if search:
        learner_query = learner_query.filter(
            or_(
                User.username.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%")
            )
        )

    if status_filter == "active":
        learner_query = learner_query.filter_by(is_active=True)

    elif status_filter == "inactive":
        learner_query = learner_query.filter_by(is_active=False)

    all_learners = (
        learner_query
        .order_by(User.created_at.desc())
        .all()
    )
    total_learners = User.query.filter_by(role="player").count()
    active_learners = User.query.filter_by(
        role="player",
        is_active=True
    ).count()

    inactive_learners = User.query.filter_by(
        role="player",
        is_active=False
    ).count()

    return render_template(
        "admin/learners.html",
        learners=all_learners,
        search=search,
        status_filter=status_filter,
        total_learners=total_learners,
        active_learners=active_learners,
        inactive_learners=inactive_learners
    )


def generate_category_slug(name, category_id=None):
    slug = re.sub(
        r"[^a-z0-9]+", "-", name.lower()
    ).strip("-")

    base_slug = slug
    counter = 1

    while True:
        existing = Category.query.filter_by(slug=slug).first()
        if not existing or existing.id == category_id:
            return slug

        counter += 1
        slug = f"{base_slug}-{counter}"


@admin.route("/categories")
def categories():
    all_categories = (Category.query.order_by(Category.created_at.desc()).all())

    return render_template("admin/categories.html", categories=all_categories)


@admin.route("/categories/add", methods=["GET", "POST"])
def add_category():
    form = CategoryForm()

    if form.validate_on_submit():
        name = form.name.data.strip()
        existing = Category.query.filter(func.lower(Category.name) == name.lower()).first()

        if existing:
            flash("Category with that name already exists.", "warning")
            return render_template(
                "admin/category-form.html",
                form=form,
                page_title="Add Category"
            )

        category = Category(
            name=name,
            slug=generate_category_slug(name),
            description=form.description.data.strip() if form.description.data else None,
            icon=(form.icon.data or "").strip() or "bi-collection"
        )

        db.session.add(category)
        db.session.commit()

        flash("Category created.", "success")
        return redirect(url_for("admin.categories"))

    return render_template(
        "admin/category-form.html",
        form=form,
        page_title="Add Category"
    )


@admin.route("/categories/<int:category_id>/edit", methods=["GET", "POST"])
def edit_category(category_id):
    category = Category.query.get_or_404(category_id)
    form = CategoryForm(obj=category)

    if form.validate_on_submit():
        name = form.name.data.strip()

        existing = Category.query.filter(
            func.lower(Category.name) == name.lower(),
            Category.id != category.id
        ).first()

        if existing:
            flash("Another category already uses that name.", "warning")
            return render_template(
                "admin/category-form.html",
                form=form,
                category=category,
                page_title="Edit Category"
            )

        category.name = name
        category.slug = generate_category_slug(name, category_id=category.id)
        category.description = (
            (form.description.data or "").strip()
            if form.description.data else None
        )
        category.icon = (form.icon.data or "").strip() or "bi-collection"

        db.session.commit()

        flash("Category updated.", "success")
        return redirect(url_for("admin.categories"))

    return render_template(
        "admin/category-form.html",
        form=form,
        category=category,
        page_title="Edit Category"
    )


@admin.route("/categories/<int:category_id>/toggle", methods=["POST"])
def toggle_category(category_id):
    category = Category.query.get_or_404(category_id)
    category.is_active = not category.is_active

    db.session.commit()

    status = "activated" if category.is_active else "deactivated"

    flash(f"Category {status}", "success")
    return redirect(url_for("admin.categories"))


def generate_quiz_slug(title):
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")

    base_slug = slug
    counter = 1

    while Quiz.query.filter_by(slug=slug).first():
        counter += 1
        slug = f"{base_slug}-{counter}"

    return slug


def populate_quiz_categories(form, current_category_id=None):
    categories = (
        Category.query
        .filter_by(is_active=True)
        .order_by(Category.name.asc())
        .all()
    )

    # Retain an existing inactive category when editing
    if current_category_id:
        current_category = db.session.get(Category, current_category_id)

        if (current_category and current_category not in categories):
            categories.append(current_category)
            categories.sort(key=lambda category: category.name.lower())

    form.category_id.choices = [(category.id, category.name) for category in categories]
    return categories


@admin.route("/quizzes")
def quizzes():
    all_quizzes = (
        Quiz.query
        .order_by(Quiz.created_at.desc())
        .all()
    )

    return render_template("admin/quizzes.html", quizzes=all_quizzes)


@admin.route("/quizzes/add", methods=["GET", "POST"])
def add_quiz():
    form = QuizForm()
    categories = populate_quiz_categories(form)

    if not categories:
        flash("Create an active category before adding a quiz.", "warning")
        return redirect(url_for("admin.categories"))

    if form.validate_on_submit():
        quiz = Quiz(
            title=form.title.data.strip(),
            slug=generate_quiz_slug(form.title.data),
            description=(form.description.data.strip() 
                         if form.description.data else None
            ),
            category_id=form.category_id.data,
            difficulty=form.difficulty.data,
            time_limit_minutes=form.time_limit_minutes.data,
            passing_score=form.passing_score.data,
            randomize_questions=form.randomize_questions.data,
            randomize_options=form.randomize_options.data,
            show_explanations=form.show_explanations.data,
            is_published=False
        )

        db.session.add(quiz)
        db.session.commit()

        flash("Quiz created, you can now add questions.", "success")
        return redirect(url_for("admin.quizzes"))

    if form.is_published.data:
        flash("New quizzes are saved as drafts. Add questions before publishing.", "info")

    return render_template(
        "admin/quiz-form.html",
        form=form,
        page_title="Create Quiz",
        quiz=None
    )


@admin.route("/quizzes/<int:quiz_id>/edit", methods=["GET", "POST"])
def edit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    form = QuizForm(obj=quiz)

    populate_quiz_categories(form, current_category_id=quiz.category_id)

    if form.validate_on_submit():
        quiz.title = form.title.data.strip()
        quiz.description = (form.description.data.strip()
            if form.description.data else None
        )
        quiz.category_id = form.category_id.data
        quiz.difficulty = form.difficulty.data
        quiz.time_limit_minutes = form.time_limit_minutes.data
        quiz.passing_score = form.passing_score.data
        quiz.randomize_questions = form.randomize_questions.data
        quiz.randomize_options = form.randomize_options.data
        quiz.show_explanations = form.show_explanations.data

        cannot_publish = form.is_published.data and not quiz.questions
        quiz.is_published = (False if cannot_publish else form.is_published.data)

        db.session.commit()

        if cannot_publish:
            flash("Add questions before publishing the quiz.", "warning")
        else:
            flash("Quiz updated.", "success")

        return redirect(url_for("admin.quizzes"))

    return render_template(
        "admin/quiz-form.html",
        form=form,
        page_title="Edit Quiz",
        quiz=quiz
    )


@admin.route("/quizzes/<int:quiz_id>/toggle-publish", methods=["POST"])
def toggle_quiz_publish(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    if not quiz.is_published and not quiz.questions:
        flash("The quiz needs at least one question before publishing.", "warning")
        return redirect(url_for("admin.quizzes"))

    quiz.is_published = not quiz.is_published
    db.session.commit()

    status = "published" if quiz.is_published else "unpublished"

    flash(f"Quiz {status}", "success")
    return redirect(url_for("admin.quizzes"))


@admin.route("/quiz-trials")
def quiz_trials():
    search = request.args.get("q", "").strip()
    status_filter = request.args.get("status", "all")

    attempts_query = QuizAttempt.query.join(
        User,
        QuizAttempt.user_id == User.id
    ).join(
        Quiz,
        QuizAttempt.quiz_id == Quiz.id
    )

    if search:
        search_term = f"%{search}%"
        attempts_query = attempts_query.filter(
            or_(
                User.username.ilike(search_term),
                User.email.ilike(search_term),
                Quiz.title.ilike(search_term)
            )
        )

    if status_filter != "all":
        attempts_query = attempts_query.filter(QuizAttempt.status == status_filter)

    attempts = attempts_query.order_by(QuizAttempt.started_at.desc()).all()
    total_attempts = QuizAttempt.query.count()
    completed_attempts = QuizAttempt.query.filter_by(status="completed").count()
    in_progress_attempts = QuizAttempt.query.filter_by(status="in_progress").count()

    average_score = db.session.query(
        func.avg(QuizAttempt.percentage)
    ).filter_by(status="completed").scalar() or 0

    return render_template(
        "admin/quiz-trials.html",
        attempts=attempts,
        search=search,
        status_filter=status_filter,
        total_attempts=total_attempts,
        completed_attempts=completed_attempts,
        in_progress_attempts=in_progress_attempts,
        average_score=round(average_score, 1)
    )


@admin.route("/reports")
def reports():
    completed_attempts = QuizAttempt.query.filter_by(status="completed").all()
    total_attempts = QuizAttempt.query.count()
    total_learners = User.query.filter_by(role="player").count()
    total_quizzes = Quiz.query.filter_by(is_published=True).count()
    completed_count = len(completed_attempts)
    average_score = 0
    passed_count = 0
    failed_count = 0

    if completed_count:
        average_score = round(sum(attempt.percentage for attempt in completed_attempts) / completed_count, 1)

        for attempt in completed_attempts:
            if attempt.percentage >= attempt.quiz.passing_score:
                passed_count += 1
            else:
                failed_count += 1

    pass_rate = round((passed_count / completed_count) * 100, 1) if completed_count else 0

    # Quiz performance
    quiz_performance = []
    quizzes = Quiz.query.all()

    for quiz in quizzes:
        quiz_attempts = [
            attempt for attempt in completed_attempts
            if attempt.quiz_id == quiz.id
        ]

        if quiz_attempts:
            quiz_average = round(
                sum(attempt.percentage for attempt in quiz_attempts) / len(quiz_attempts), 1
            )
            quiz_performance.append({
                "title": quiz.title,
                "attempts": len(quiz_attempts),
                "average_score": quiz_average,
                "difficulty": quiz.difficulty
            })

    quiz_performance.sort(
        key=lambda item: item["average_score"],
        reverse=True
    )

    # Category performance
    category_performance = []
    categories = Category.query.all()

    for category in categories:
        category_quizzes = [
            quiz for quiz in quizzes
            if quiz.category_id == category.id
        ]

        category_quiz_ids = {
            quiz.id for quiz in category_quizzes
        }

        category_attempts = [
            attempt for attempt in completed_attempts
            if attempt.quiz_id in category_quiz_ids
        ]

        if category_attempts:
            category_average = round(
                sum(attempt.percentage for attempt in category_attempts) / len(category_attempts), 1
            )

            category_performance.append({
                "name": category.name,
                "attempts": len(category_attempts),
                "average_score": category_average
            })

    category_performance.sort(
        key=lambda item: item["average_score"],
        reverse=True
    )

    # Individual learner performance
    learners = User.query.filter_by(role="player").order_by(User.username.asc()).all()
    all_learner_attempts = QuizAttempt.query.order_by(QuizAttempt.started_at.desc()).all()

    attempts_by_learner = {}
    for attempt in all_learner_attempts:
        attempts_by_learner.setdefault(attempt.user_id, []).append(attempt)

    learner_performance = []
    for learner in learners:
        learner_attempts = attempts_by_learner.get(learner.id, [])

        completed_learner_attempts = [
            attempt for attempt in learner_attempts
            if attempt.status == "completed"
        ]

        completed_total = len(completed_learner_attempts)
        average = 0
        pass_count = 0
        best_score = None
        lowest_score = None

        if completed_total:
            scores = [
                attempt.percentage
                for attempt in completed_learner_attempts
            ]

            average = round(sum(scores) / completed_total, 1)
            best_score = round(max(scores), 1)
            lowest_score = round(min(scores), 1)

            for attempt in completed_learner_attempts:
                if attempt.percentage >= attempt.quiz.passing_score:
                    pass_count += 1

        pass_rate = round(
            (pass_count / completed_total) * 100, 1
        ) if completed_total else 0

        if completed_total == 0:
            performance_status = "Not enough data"
        elif average >= 80:
            performance_status = "Excellent"
        elif average >= 60:
            performance_status = "Good"
        else:
            performance_status = "Pathetic - needs improvement"

        learner_performance.append({
            "id": learner.id,
            "username": learner.username,
            "email": learner.email,
            "total_attempts": len(learner_attempts),
            "completed_attempts": completed_total,
            "average_score": average,
            "pass_rate": pass_rate,
            "best_score": best_score,
            "lowest_score": lowest_score,
            "performance_status": performance_status
        })

    return render_template(
        "admin/reports.html",
        total_attempts=total_attempts,
        total_learners=total_learners,
        total_quizzes=total_quizzes,
        completed_count=completed_count,
        average_score=average_score,
        passed_count=passed_count,
        failed_count=failed_count,
        pass_rate=pass_rate,
        quiz_performance=quiz_performance,
        category_performance=category_performance,
        learner_performance=learner_performance
    )


@admin.route("/reports/learner/<int:learner_id>/download")
def download_learner_report(learner_id):
    learner = User.query.filter_by(
        id=learner_id, role="player"
    ).first_or_404()

    attempts = (
        QuizAttempt.query
        .filter_by(
            user_id=learner.id,
            status="completed"
        )
        .order_by(
            QuizAttempt.completed_at.desc(),
            QuizAttempt.started_at.desc()
        )
        .all()
    )

    pdf_buffer = generate_learner_report(learner, attempts)
    safe_username = secure_filename(learner.username) or "learner"

    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"quizverse_report_{safe_username}.pdf"
    )


# =========================================
# LEARNER ACHIEVEMENTS MANAGEMENT
# =========================================
@admin.route("/achievements")
def achievements():
    learner_achievements = (
        db.session.query(
            User, func.count(UserAchievement.id).label("unlocked_count")
        )
        .outerjoin(
            UserAchievement,
            User.id == UserAchievement.user_id
        )
        .filter(User.role == "player")
        .group_by(User.id)
        .order_by(User.username.asc())
        .all()
    )

    total_achievements = Achievement.query.count()
    total_unlocked = UserAchievement.query.count()

    return render_template(
        "admin/achievements.html",
        learner_achievements=learner_achievements,
        total_learners=len(learner_achievements),
        total_achievements=total_achievements,
        total_unlocked=total_unlocked
    )


@admin.route("/achievements/learner/<int:learner_id>")
def learner_achievements(learner_id):
    learner = User.query.filter_by(
        id=learner_id,
        role="player"
    ).first_or_404()

    unlocked_achievements = (
        UserAchievement.query
        .filter_by(user_id=learner.id)
        .order_by(UserAchievement.unlocked_at.desc())
        .all()
    )
    total_achievements = Achievement.query.count()

    return render_template(
        "admin/learner-achievements.html",
        learner=learner,
        unlocked_achievements=unlocked_achievements,
        unlocked_count=len(unlocked_achievements),
        total_achievements=total_achievements
    )


# =========================================
# QUESTION MANAGEMENT
# =========================================
@admin.route("/questions")
def questions():
    selected_quiz_id = request.args.get("quiz_id", type=int)
    all_quizzes = Quiz.query.order_by(Quiz.title.asc()).all()

    query = (
        Question.query
        .join(Quiz)
        .order_by(Quiz.title.asc(), Question.order.asc())
    )

    selected_quiz = None
    if selected_quiz_id:
        selected_quiz = Quiz.query.get_or_404(selected_quiz_id)
        query = query.filter(Question.quiz_id == selected_quiz.id)

    all_questions = query.all()

    return render_template(
        "admin/questions.html",
        questions=all_questions,
        quizzes=all_quizzes,
        selected_quiz=selected_quiz
    )


@admin.route("/quizzes/<int:quiz_id>/questions/add", methods=["GET", "POST"])
def add_question(quiz_id):
    selected_quiz = Quiz.query.get_or_404(quiz_id)
    form = QuestionForm()

    if form.validate_on_submit():
        next_order = (
            db.session.query(db.func.max(Question.order))
            .filter_by(quiz_id=selected_quiz.id)
            .scalar()
        )

        question = Question(
            quiz_id=selected_quiz.id,
            question_text=form.question_text.data.strip(),
            option_a=form.option_a.data.strip(),
            option_b=form.option_b.data.strip(),
            option_c=form.option_c.data.strip() if form.option_c.data else None,
            option_d=form.option_d.data.strip() if form.option_d.data else None,
            correct_answer=form.correct_answer.data,
            explanation=form.explanation.data.strip() if form.explanation.data else None,
            points=form.points.data,
            difficulty=form.difficulty.data,
            order=(next_order or 0) + 1
        )

        db.session.add(question)
        db.session.commit()

        flash("Question added.", "success")
        return redirect(url_for("admin.questions", quiz_id=selected_quiz.id))

    return render_template(
        "admin/question-form.html",
        form=form,
        quiz=selected_quiz,
        page_title="Add Question"
    )


@admin.route("/questions/<int:question_id>/edit", methods=["GET", "POST"])
def edit_question(question_id):
    question = Question.query.get_or_404(question_id)
    form = QuestionForm(obj=question)

    if form.validate_on_submit():
        question.question_text = form.question_text.data.strip()
        question.option_a = form.option_a.data.strip()
        question.option_b = form.option_b.data.strip()
        question.option_c = (
            form.option_c.data.strip() if form.option_c.data else None
        )
        question.option_d = (
            form.option_d.data.strip() if form.option_d.data else None
        )
        question.correct_answer = form.correct_answer.data
        question.explanation = (
            form.explanation.data.strip()
            if form.explanation.data else None
        )
        question.points = form.points.data
        question.difficulty = form.difficulty.data

        db.session.commit()

        flash("Question updated.", "success")
        return redirect(url_for("admin.questions", quiz_id=question.quiz_id))

    return render_template(
        "admin/question-form.html",
        form=form,
        quiz=question.quiz,
        question=question,
        page_title="Edit Question"
    )


@admin.route("/questions/<int:question_id>/delete", methods=["POST"])
def delete_question(question_id):
    question = Question.query.get_or_404(question_id)
    quiz_id = question.quiz_id

    existing_answers = AttemptAnswer.query.filter_by(question_id=question.id).first()
    if existing_answers:
        flash("This question can't be deleted because learners have already answered it.", "warning")
        return redirect(url_for("admin.questions", quiz_id=quiz_id))

    db.session.delete(question)
    db.session.commit()
    flash("Question deleted.", "success")
    
    return redirect(url_for("admin.questions", quiz_id=quiz_id))


# =========================================
# LEARNER DETAILS
# =========================================
@admin.route("/learners/<int:learner_id>")
def learner_details(learner_id):
    learner = User.query.filter_by(
        id=learner_id,
        role="player"
    ).first_or_404()

    attempts = (
        QuizAttempt.query
        .filter_by(user_id=learner.id)
        .order_by(QuizAttempt.started_at.desc())
        .all()
    )

    completed_attempts = [
        attempt for attempt in attempts
        if attempt.status == "completed"
    ]

    total_attempts = len(attempts)
    completed_count = len(completed_attempts)

    average_score = 0

    if completed_count:
        average_score = round(
            sum(attempt.percentage for attempt in completed_attempts) / completed_count, 1
        )

    return render_template(
        "admin/learner-details.html",
        learner=learner,
        attempts=attempts,
        total_attempts=total_attempts,
        completed_count=completed_count,
        average_score=average_score
    )


# =========================================
# TOGGLE LEARNER ACCOUNT
# =========================================
@admin.route("/learners/<int:learner_id>/toggle", methods=["POST"])
def toggle_learner(learner_id):
    learner = User.query.filter_by(
        id=learner_id,
        role="player"
    ).first_or_404()

    learner.is_active = not learner.is_active

    db.session.commit()

    if learner.is_active:
        flash(f"{learner.username}'s account activated.", "success")
    else:
        flash(f"{learner.username}'s account deactivated.", "warning")

    return redirect(url_for("admin.learner_details", learner_id=learner.id))


# =========================================
# EDIT LEARNER
# =========================================
@admin.route("/learners/<int:learner_id>/edit", methods=["GET", "POST"])
def edit_learner(learner_id):
    learner = User.query.filter_by(
        id=learner_id,
        role="player"
    ).first_or_404()

    form = LearnerEditForm(obj=learner)
    if form.validate_on_submit():
        username = form.username.data.strip()
        email = form.email.data.strip().lower()

        existing_username = User.query.filter(
            func.lower(User.username) == username.lower(),
            User.id != learner.id
        ).first()

        existing_email = User.query.filter(
            func.lower(User.email) == email,
            User.id != learner.id
        ).first()

        if existing_username:
            form.username.errors.append("Username already taken.")

        if existing_email:
            form.email.errors.append("Email address already registered.")

        if not existing_username and not existing_email:
            learner.username = username
            learner.email = email

            # Update pswd only when a new one is provided
            if form.new_password.data:
                learner.set_password(form.new_password.data)

            db.session.commit()
            flash("Learner details updated.", "success")
            return redirect(url_for("admin.learner_details", learner_id=learner.id))
        
    return render_template("admin/learner-edit.html", form=form, learner=learner)

