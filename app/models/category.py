from datetime import datetime, timezone
from app.extensions import db

class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(
        db.Integer, 
        primary_key=True
    )

    name = db.Column(
        db.String(60),
        unique=True,
        nullable=False,
        index=True
    )

    slug = db.Column(
        db.String(100),
        unique=True,
        nullable=False,
        index=True
    )

    description = db.Column(
        db.Text, 
        nullable=True
    )

    icon = db.Column(
        db.String(50),
        nullable=False,
        default="bi-collection"
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    def __repr__(self):
        return f"<Category {self.name}>"
