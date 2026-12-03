from datetime import datetime, timezone
from app.extensions import db

class UserAchievement(db.Model):
    __tablename__ = "user_achievements"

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

    achievement_id = db.Column(
        db.Integer,
        db.ForeignKey("achievements.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    unlocked_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "achievement_id",
            name="unique_user_achievement"
        ),
    )

    user = db.relationship(
        "User",
        backref=db.backref("achievements", lazy=True)
    )

    achievement = db.relationship(
        "Achievement",
        backref=db.backref("unlocked_by", lazy=True)
    )

    def __repr__(self):
        return f"<UserAchievement {self.user_id}:{self.achievement_id}>"
    