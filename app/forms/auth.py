from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    EmailField,
    PasswordField,
    BooleanField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Email,
    Length,
    EqualTo,
    Regexp,
    ValidationError
)
from app.models import User
from email_validator import validate_email, EmailNotValidError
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


def suggest_email_domain(email):
    domain = email.rsplit("@", 1)[-1].lower()
    for common_domain in COMMON_EMAIL_DOMAINS:
        similarity = SequenceMatcher(None, domain, common_domain).ratio()
        if domain != common_domain and similarity >= 0.85:
            return common_domain

    return None

 
class RegistrationForm(FlaskForm):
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

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Length(
                min=8,
                message="Password must contain at least 8 characters."
            )
        ]
    )

    confirm_password = PasswordField(
        "Confirm password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match.")
        ]
    )

    submit = SubmitField("Create Account")

    def validate_username(self, username):
        existing_user = User.query.filter_by(username=username.data.strip()).first()
        if existing_user:
            raise ValidationError("Username already taken.")

    def validate_email(self, email):
        email_address = email.data.strip().lower()
        suggested_domain = suggest_email_domain(email_address)
        if suggested_domain:
            raise ValidationError(f"Did you mean @{suggested_domain}? Check the email address.")

        try:
            validated = validate_email(email_address, check_deliverability=True)
            email.data = validated.normalized

        except EmailNotValidError:
            raise ValidationError("Enter valid email address.")

        existing_user = User.query.filter_by(email=email.data).first()
        if existing_user:
            raise ValidationError("Email address already registered.")
        

class LoginForm(FlaskForm):
    email = EmailField(
        "Email address",
        validators=[
            DataRequired(),
            Email(),
            Length(max=100)
        ]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired()]
    )

    remember = BooleanField("Remember me")

    submit = SubmitField("Sign In")


class ForgotPasswordForm(FlaskForm):
    email = EmailField(
        "Email address",
        validators=[
            DataRequired(),
            Email(),
            Length(max=100)
        ]
    )

    username = StringField(
        "Username",
        validators=[
            DataRequired(),
            Length(min=2, max=50)
        ]
    )

    submit = SubmitField("Verify Account")

    def validate_email(self, email):
        email_address = email.data.strip().lower()
        suggested_domain = suggest_email_domain(email_address)
        if suggested_domain:
            raise ValidationError(f"Did you mean @{suggested_domain}? Check the email address.")

        try:
            validated = validate_email(email_address, check_deliverability=True)
            email.data = validated.normalized

        except EmailNotValidError:
            raise ValidationError("Enter valid email address.")


class ResetPasswordForm(FlaskForm):
    password = PasswordField(
        "New Password",
        validators=[
            DataRequired(),
            Length(
                min=8,
                message="Password must contain at least 8 characters."
            )
        ]
    )

    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[
            DataRequired(),
            EqualTo(
                "password",
                message="Passwords must match."
            )
        ]
    )

    submit = SubmitField("Update Password")

