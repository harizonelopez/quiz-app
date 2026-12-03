from datetime import datetime, timezone
from app.extensions import db

class Question(db.Model):
    __tablename__ = "questions"

    id = db.Column(
        db.Integer, 
        primary_key=True
    )

    quiz_id = db.Column(
        db.Integer,
        db.ForeignKey("quizzes.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    question_text = db.Column(
        db.Text, 
        nullable=False
    )

    question_type = db.Column(
        db.String(20),
        nullable=False,
        default="multiple_choice"
    )

    option_a = db.Column(
        db.String(500), 
        nullable=False
    )
    option_b = db.Column(
        db.String(500), 
        nullable=False
    )
    option_c = db.Column(
        db.String(500), 
        nullable=True
    )
    option_d = db.Column(
        db.String(500), 
        nullable=True
    )

    correct_answer = db.Column(
        db.String(1),
        nullable=False
    )

    explanation = db.Column(
        db.Text, 
        nullable=True
    )

    points = db.Column(
        db.Integer,
        nullable=False,
        default=1
    )

    difficulty = db.Column(
        db.String(20),
        nullable=False,
        default="medium"
    )

    order = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    quiz = db.relationship(
        "Quiz",
        backref=db.backref(
            "questions",
            lazy=True,
            cascade="all, delete-orphan"
        )
    )

    def __repr__(self):
        return f"<Question {self.id}>"
