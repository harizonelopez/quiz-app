from datetime import datetime, timezone
from app.extensions import db

class AttemptAnswer(db.Model):
    __tablename__ = "attempt_answers"

    id = db.Column(
        db.Integer, 
        primary_key=True
    )

    attempt_id = db.Column(
        db.Integer,
        db.ForeignKey("quiz_attempts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    question_id = db.Column(
        db.Integer,
        db.ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    selected_answer = db.Column(
        db.String(1),
        nullable=True
    )

    is_correct = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    points_earned = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    answered_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        db.UniqueConstraint(
            "attempt_id",
            "question_id",
            name="unique_attempt_question"
        ),
    )

    attempt = db.relationship(
        "QuizAttempt",
        backref=db.backref(
            "answers",
            cascade="all, delete-orphan"
        )
    )

    question = db.relationship(
        "Question",
        backref="attempt_answers"
    )

    def __repr__(self):
        return f"<AttemptAnswer {self.id}>"

