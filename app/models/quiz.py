from datetime import datetime, timezone
from app.extensions import db

class Quiz(db.Model):
    __tablename__ = "quizzes"

    id = db.Column(
        db.Integer, 
        primary_key=True
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id"),
        nullable=False,
        index=True
    )

    title = db.Column(
        db.String(150), 
        nullable=False
    )

    slug = db.Column(
        db.String(180),
        unique=True,
        nullable=False,
        index=True
    )

    description = db.Column(
        db.Text, 
        nullable=True
    )

    difficulty = db.Column(
        db.String(20),
        nullable=False,
        default="medium"
    )

    time_limit_minutes = db.Column(
        db.Integer,
        nullable=True
    )

    passing_score = db.Column(
        db.Integer,
        nullable=False,
        default=50
    )

    randomize_questions = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    randomize_options = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    show_explanations = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    is_published = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    category = db.relationship(
        "Category",
        backref=db.backref("quizzes", lazy=True)
    )

    def __repr__(self):
        return f"<Quiz {self.title}>"
