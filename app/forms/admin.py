from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    EmailField,
    TextAreaField,
    SubmitField,
    PasswordField
)
from wtforms.validators import (
    DataRequired,
    ValidationError,
    Length,
    Optional,
    Regexp,
    Email,
    EqualTo
)
from difflib import SequenceMatcher

COMMON_EMAIL_DOMAINS = [
    "gmail.com",
    "yahoo.com",
    "outlook.com",
    "hotmail.com",
    "icloud.com",
    "proton.me",
    "protonmail.com",
    "live.com",
    "aol.com"
]


class CategoryForm(FlaskForm):
    name = StringField(
        "Category Name",
        validators=[
            DataRequired(message="Enter category name."),
            Length(
                min=2,
                max=60,
                message="Category name must be between 2 to 60 characters."
            )
        ]
    )

    description = TextAreaField(
        "Description",
        validators=[
            Optional(),
            Length(
                max=500,
                message="Description can't exceed 500 characters."
            )
        ]
    )

    icon = StringField(
        "Bootstrap Icon Class",
        default="bi-collection",
        validators=[
            Optional(),
            Length(max=50)
        ]
    )

    submit = SubmitField("Save Category")

class LearnerEditForm(FlaskForm):
    def validate_email(self, email):
        email.data = email.data.strip().lower()
        domain = email.data.rsplit("@", 1)[-1]
        for common_domain in COMMON_EMAIL_DOMAINS:
            similarity = SequenceMatcher(None, domain, common_domain).ratio()

            if domain != common_domain and similarity >= 0.85:
                raise ValidationError(f"Did you mean @{common_domain}? Check the email address.")
                

    username = StringField(
        "Username", 
        validators=[
            DataRequired(message="Enter name."),
            Length(min=2, max=50, message="Name must be between 2 to 50 characters."),
            Regexp(
                r"^[A-Za-z0-9]+(?:[ _'-][A-Za-z0-9]+)*$",
                message="Use letters, numbers, spaces, hyphens or apostrophes."
            )
        ]
    )

    email = EmailField(
        "Email address",
        validators=[
            DataRequired(),
            Email(),
            Length(max=100)
        ]
    )

    new_password = PasswordField(
        "New Password",
        validators=[
            Optional(),
            Length(
                min=8,
                max=128,
                message="Password must be at least 8 characters."
            )
        ]
    )

    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[
            EqualTo(
                "new_password",
                message="Passwords don't match."
            )
        ]
    )

    submit = SubmitField("Save Changes")
