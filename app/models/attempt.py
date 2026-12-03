from datetime import datetime, timezone
from app.extensions import db

class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"

    id = db.Column(
        db.Integer, 
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    quiz_id = db.Column(
        db.Integer,
        db.ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Randomize question order
    question_order = db.Column(
        db.JSON,
        nullable=True
    )

    # Randomize answer-option order for each question
    option_orders = db.Column(
        db.JSON,
        nullable=True
    )


    score = db.Column(
        db.Integer, 
        nullable=False, 
        default=0
    )

    total_questions = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    correct_answers = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    wrong_answers = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    percentage = db.Column(
        db.Float,
        nullable=False,
        default=0.0
    )

    time_taken_seconds = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="completed"
    )

    started_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    completed_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    user = db.relationship("User", backref="quiz_attempts")
    quiz = db.relationship("Quiz", backref="attempts")

    def __repr__(self):
        return f"<QuizAttempt {self.id}>"
    