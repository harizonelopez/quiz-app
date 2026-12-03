document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("quizAnswerForm");
    if (!form) return;

    const questions = Array.from(document.querySelectorAll(".quiz-question"));
    const questionButtons = Array.from(document.querySelectorAll(".question-number"));
    const previousButton = document.getElementById("previousQuestion");
    const nextButton = document.getElementById("nextQuestion");
    const submitButton = document.getElementById("submitQuiz");
    const currentQuestionNumber = document.getElementById("currentQuestionNumber");
    const questionBadge = document.getElementById("questionBadge");
    const progressBar = document.getElementById("quizProgress");
    const timerDisplay = document.getElementById("quizTimer");
    const timerCard = document.querySelector(".quiz-timer-card");
    const totalQuestions = questions.length;

    if (!totalQuestions) return;

    let currentIndex = 0;
    let remainingSeconds = 0;
    let timerInterval = null;
    let timeExpired = false;
    let isSubmitting = false;

    /* -----------------------------------------
     QUESTION NAVIGATION
     -----------------------------------------*/
    function showQuestion(index) {
        if (index < 0 || index >= totalQuestions) return;
        currentIndex = index;

        questions.forEach((question, questionIndex) => {
            question.classList.toggle(
                "active",
                questionIndex === currentIndex
            );
        });

        questionButtons.forEach((button, buttonIndex) => {
            button.classList.toggle(
                "current",
                buttonIndex === currentIndex
            );
        });

        updateProgress();
        updateNavigation();
        updateQuestionInformation();

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });
    }

    function updateNavigation() {
        previousButton.disabled = currentIndex === 0;
        const isLastQuestion = currentIndex === totalQuestions - 1;

        nextButton.hidden = isLastQuestion;
        submitButton.hidden = !isLastQuestion;
    }

    function updateQuestionInformation() {
        const displayedNumber = currentIndex + 1;
        currentQuestionNumber.textContent = displayedNumber;

        questionBadge.textContent =
            `QUESTION ${String(displayedNumber).padStart(2, "0")}`;

        const activeQuestion = questions[currentIndex];
        const pointsElement = document.querySelector(".question-points");

        if (pointsElement) {
            const points = Number(
                activeQuestion.dataset.points || 1
            );
            pointsElement.innerHTML =
                `<i class="bi bi-star-fill"></i> ${points} point${points !== 1 ? "s" : ""}`;
        }
    }

    /* -----------------------------------------
     ANSWER TRACKING
     -----------------------------------------*/
    function updateAnsweredQuestions() {
        questions.forEach((question, index) => {
            const selectedAnswer = question.querySelector(
                'input[type="radio"]:checked'
            );

            questionButtons[index].classList.toggle(
                "answered",
                Boolean(selectedAnswer)
            );
        });
        updateProgress();
    }

    function updateProgress() {
        const answeredCount = questions.filter(question => {
            return question.querySelector(
                'input[type="radio"]:checked'
            );
        }).length;

        const progressPercentage =
            (answeredCount / totalQuestions) * 100;

        progressBar.style.width = `${progressPercentage}%`;
    }

    questions.forEach((question, index) => {
        question.addEventListener("change", updateAnsweredQuestions);

        questionButtons[index].addEventListener("click", () => {
            showQuestion(index);
        });
    });

    /* -----------------------------------------
     PREVIOUS / NEXT BUTTONS
     -----------------------------------------*/
    previousButton.addEventListener("click", () => {
        showQuestion(currentIndex - 1);
    });

    nextButton.addEventListener("click", () => {
        showQuestion(currentIndex + 1);
    });

    /* -----------------------------------------
     COUNTDOWN TIMER
     -----------------------------------------*/
    function formatTime(seconds) {
        const minutes = Math.floor(seconds / 60);
        const remaining = seconds % 60;

        return (
            String(minutes).padStart(2, "0") +
            ":" +
            String(remaining).padStart(2, "0")
        );
    }

    function updateTimer() {
        timerDisplay.textContent = formatTime(remainingSeconds);
        timerCard.classList.remove("warning", "danger");
        if (remainingSeconds <= 60) {
            timerCard.classList.add("danger");
        } else if (remainingSeconds <= 300) {
            timerCard.classList.add("warning");
        }
    }

    function expireQuiz() {
        if (isSubmitting) return;
        timeExpired = true;
        timerDisplay.textContent = "00:00";
        timerCard.classList.add("danger");

        clearInterval(timerInterval);
        alert("Your quiz time has expired. Your answers will now be submitted.");

        form.requestSubmit();
    }

    function startTimer() {
        const initialTime = timerDisplay.textContent.trim();
        const parts = initialTime.split(":").map(Number);

        if (
            parts.length !== 2 ||
            parts.some(value => !Number.isFinite(value))
        ) {
            timerDisplay.textContent = "--:--";
            return;
        }

        remainingSeconds = parts[0] * 60 + parts[1];

        if (remainingSeconds <= 0) {
            timerDisplay.textContent = "--:--";
            return;
        }

        updateTimer();

        timerInterval = setInterval(() => {
            remainingSeconds--;
            updateTimer();

            if (remainingSeconds <= 0) {
                expireQuiz();
            }
        }, 1000);
    }

    /* -----------------------------------------
     QUIZ SUBMISSION
     -----------------------------------------*/
    form.addEventListener("submit", event => {
        if (isSubmitting) {
            event.preventDefault();
            return;
        }

        isSubmitting = true;

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.innerHTML = '<i class="bi bi-hourglass-split"></i> Submitting...';
        }

        clearInterval(timerInterval);
    });

    /* -----------------------------------------
     INITIALIZE
     -----------------------------------------*/
    showQuestion(0);
    updateAnsweredQuestions();
    startTimer();
});

