from datetime import datetime, timezone
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_learner_report(user, attempts):
    """Generate a PDF performance report for a learner."""

    attempts = [
        attempt for attempt in attempts
        if attempt.status == "completed"
    ]

    buffer = BytesIO()
    navy = colors.HexColor("#172554")
    teal = colors.HexColor("#0F766E")
    light = colors.HexColor("#F1F5F9")
    muted = colors.HexColor("#64748B")

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="QuizVerse Learner Report",
        author="QuizVerse",
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=23,
        leading=28,
        textColor=navy,
        alignment=TA_CENTER,
        spaceAfter=5,
    ))

    styles.add(ParagraphStyle(
        name="Subtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=muted,
        alignment=TA_CENTER,
        spaceAfter=18,
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=teal,
        spaceBefore=12,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
    ))

    story = []
    total_completed = len(attempts)

    average_score = (
        sum(a.percentage for a in attempts) / total_completed
        if total_completed else 0
    )

    passed_attempts = [
        a for a in attempts
        if a.quiz and a.percentage >= a.quiz.passing_score
    ]

    pass_rate = (
        (len(passed_attempts) / total_completed) * 100
        if total_completed else 0
    )

    strongest = max(attempts, key=lambda a: a.percentage) if attempts else None
    weakest = min(attempts, key=lambda a: a.percentage) if attempts else None

    report_date = datetime.now(timezone.utc).strftime("%d %B %Y")

    # Header
    story.append(Paragraph("QUIZVERSE", styles["ReportTitle"]))
    story.append(Paragraph(
        "LEARNER PERFORMANCE REPORT",
        styles["Subtitle"]
    ))

    # Learner information
    story.append(Paragraph("Learner Information", styles["SectionHeading"]))

    learner_data = [
        ["Username", escape(user.username)],
        ["Email", escape(user.email)],
        [
            "Member Since",
            user.created_at.strftime("%d %B %Y")
            if user.created_at else "N/A"
        ],
        ["Report Generated", report_date],
    ]

    learner_table = Table(
        learner_data,
        colWidths=[45 * mm, 125 * mm]
    )

    learner_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), light),
        ("TEXTCOLOR", (0, 0), (0, -1), navy),
        ("TEXTCOLOR", (1, 0), (1, -1), colors.HexColor("#334155")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
    ]))

    story.append(learner_table)

    # Performance summary
    story.append(Paragraph("Performance Summary", styles["SectionHeading"]))
    summary_data = [
        ["Completed Quizzes", "Average Score", "Pass Rate"],
        [
            str(total_completed),
            f"{average_score:.1f}%",
            f"{pass_rate:.1f}%"
        ],
    ]

    summary_table = Table(
        summary_data,
        colWidths=[56 * mm, 56 * mm, 58 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1), light),
        ("TEXTCOLOR", (0, 1), (-1, 1), navy),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 11),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.white),
    ]))

    story.append(summary_table)

    # Strongest and weakest performance
    story.append(Paragraph(
        "Performance Highlights",
        styles["SectionHeading"]
    ))

    if strongest and weakest:
        highlight_data = [
            ["Strongest Performance", "Weakest Performance"],
            [
                Paragraph(
                    f"{escape(strongest.quiz.title if strongest.quiz else 'Quiz unavailable')}"
                    f"<br/><b>{strongest.percentage:.1f}%</b>",
                    styles["SmallText"]
                ),
                Paragraph(
                    f"{escape(weakest.quiz.title if weakest.quiz else 'Quiz unavailable')}"
                    f"<br/><b>{weakest.percentage:.1f}%</b>",
                    styles["SmallText"]
                ),
            ],
        ]
    else:
        highlight_data = [
            ["Performance Highlights"],
            ["No completed quizzes available yet."],
        ]

    highlight_table = Table(
        highlight_data,
        colWidths=[85 * mm, 85 * mm] if strongest else [170 * mm]
    )

    highlight_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), teal),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, -1), light),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.white),
    ]))

    story.append(highlight_table)

    # Individual quiz results
    story.append(Paragraph(
        "Individual Quiz Results",
        styles["SectionHeading"]
    ))

    result_data = [[
        "Quiz",
        "Date",
        "Score",
        "Percentage",
        "Result",
    ]]

    for attempt in attempts:
        quiz_title = escape(
            attempt.quiz.title if attempt.quiz else "Quiz unavailable"
        )

        completed_date = attempt.completed_at or attempt.started_at

        date_text = (
            completed_date.strftime("%d %b %Y")
            if completed_date else "N/A"
        )

        passed = (
            attempt.quiz
            and attempt.percentage >= attempt.quiz.passing_score
        )

        result_data.append([
            Paragraph(quiz_title, styles["SmallText"]),
            date_text,
            f"{attempt.correct_answers}/{attempt.total_questions}",
            f"{attempt.percentage:.1f}%",
            "Pass" if passed else "Needs Improvement",
        ])

    if total_completed == 0:
        result_data.append([
            Paragraph("No completed quizzes yet.", styles["SmallText"]),
            "-", "-", "-", "-"
        ])

    results_table = Table(
        result_data,
        colWidths=[58 * mm, 25 * mm, 20 * mm, 25 * mm, 42 * mm],
        repeatRows=1,
    )

    results_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), navy),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            light
        ]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("PADDING", (0, 0), (-1, -1), 7),
    ]))

    story.append(results_table)

    # Learner achievements
    story.append(Paragraph(
        "Achievements Earned",
        styles["SectionHeading"]
    ))

    unlocked_achievements = [
        item for item in user.achievements
        if item.achievement
    ]

    if unlocked_achievements:
        achievement_data = [[
            "Achievement",
            "Description",
            "Date Unlocked",
        ]]

        for item in unlocked_achievements:
            achievement = item.achievement

            unlocked_date = (
                item.unlocked_at.strftime("%d %b %Y")
                if item.unlocked_at else "N/A"
            )

            achievement_data.append([
                Paragraph(
                    f"<b>{escape(achievement.name)}</b>",
                    styles["SmallText"]
                ),
                Paragraph(
                    escape(achievement.description or "No description available."),
                    styles["SmallText"]
                ),
                unlocked_date,
            ])

        achievement_table = Table(
            achievement_data,
            colWidths=[43 * mm, 87 * mm, 40 * mm],
            repeatRows=1,
        )

        achievement_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), teal),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                light
            ]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
            ("PADDING", (0, 0), (-1, -1), 8),
        ]))

        story.append(achievement_table)

    else:
        story.append(Paragraph(
            "No achievements have been unlocked yet. "
            "Keep completing quizzes to earn your first achievement.",
            styles["Normal"]
        ))

    # Overall progress
    story.append(Paragraph(
        "Overall Learning Progress",
        styles["SectionHeading"]
    ))

    if total_completed:
        progress_text = (
            f"You have completed <b>{total_completed}</b> quizzes, "
            f"achieving an average score of <b>{average_score:.1f}%</b>. "
            f"Your pass rate is <b>{pass_rate:.1f}%</b>. "
        )

        if average_score >= 80:
            progress_text += "Excellent work! Keep challenging yourself."
        elif average_score >= 50:
            progress_text += "You are making progress. Keep practising to improve."
        else:
            progress_text += "Continue practising and reviewing explanations to strengthen your understanding."
    else:
        progress_text = (
            "You have not completed any quizzes yet. "
            "Start taking quizzes to build your learning progress."
        )

    story.append(Paragraph(progress_text, styles["Normal"]))
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "Generated by QuizVerse | Learn. Practice. Achieve.",
        styles["Subtitle"]
    ))

    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(muted)
        canvas.drawRightString(
            A4[0] - 18 * mm,
            10 * mm,
            f"Page {doc.page}"
        )
        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)
    return buffer
