from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    SelectField,
    IntegerField,
    BooleanField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange,
    Optional
)
from wtforms.validators import ValidationError


class QuizForm(FlaskForm):
    title = StringField(
        "Quiz Title",
        validators=[
            DataRequired(message="Enter quiz title."),
            Length(min=3, max=150)
        ]
    )

    description = TextAreaField(
        "Description",
        validators=[
            Optional(),
            Length(max=1000)
        ]
    )

    category_id = SelectField(
        "Category",
        coerce=int,
        validators=[
            DataRequired(message="Select a category.")
        ]
    )

    difficulty = SelectField(
        "Difficulty",
        choices=[
            ("easy", "Easy"),
            ("medium", "Medium"),
            ("hard", "Hard")
        ],
        default="medium",
        validators=[DataRequired()]
    )

    time_limit_minutes = IntegerField(
        "Time Limit (Minutes)",
        validators=[
            Optional(),
            NumberRange(min=1, max=50)
        ]
    )

    passing_score = IntegerField(
        "Passing Score (%)",
        default=65,
        validators=[
            DataRequired(),
            NumberRange(min=1, max=100)
        ]
    )

    randomize_questions = BooleanField(
        "Randomise Questions",
        default=True
    )

    randomize_options = BooleanField(
        "Randomise Answer Options",
        default=True
    )

    show_explanations = BooleanField(
        "Show Explanations",
        default=True
    )

    is_published = BooleanField(
        "Publish Quiz"
    )

    submit = SubmitField("Save Quiz")


class QuestionForm(FlaskForm):
    question_text = TextAreaField("Question", validators=[
        DataRequired(message="Enter the question."),
        Length(min=5, max=800)
    ])

    option_a = StringField("Option A", validators=[
        DataRequired(message="Enter option A."),
        Length(max=200)
    ])

    option_b = StringField("Option B", validators=[
        DataRequired(message="Enter option B."),
        Length(max=200)
    ])

    option_c = StringField("Option C", validators=[
        Optional(),
        Length(max=200)
    ])

    option_d = StringField("Option D", validators=[
        Optional(),
        Length(max=200)
    ])

    correct_answer = SelectField(
        "Correct Answer",
        choices=[
            ("A", "Option A"),
            ("B", "Option B"),
            ("C", "Option C"),
            ("D", "Option D")
        ],
        validators=[DataRequired()]
    )

    explanation = TextAreaField("Answer Explanation", validators=[
        Optional(),
        Length(max=500)
    ])

    points = IntegerField("Points", default=1, validators=[
        DataRequired(),
        NumberRange(min=1, max=100)
    ])

    difficulty = SelectField("Difficulty", choices=[
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard")
    ], default="medium", validators=[DataRequired()])

    submit = SubmitField("Save Question")

    def validate_correct_answer(self, field):
        selected_option = getattr(self, f"option_{field.data.lower()}")

        if not selected_option.data or not selected_option.data.strip():
            raise ValidationError("The selected correct answer must have an option value.")
