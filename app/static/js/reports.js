document.addEventListener("DOMContentLoaded", function () {
    const dataElement = document.getElementById("reports-chart-data");
    if (!dataElement || typeof Chart === "undefined") {
        return;
    }

    const reportData = JSON.parse(dataElement.textContent);

    Chart.defaults.color = "#9ba8c7";
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.font.size = 11;

    const gridColor = "rgba(148, 163, 184, 0.10)";

    const tooltipOptions = {
        backgroundColor: "#111c35",
        titleColor: "#f1f5ff",
        bodyColor: "#cbd5e1",
        borderColor: "rgba(148, 163, 184, 0.2)",
        borderWidth: 1,
        padding: 12,
        cornerRadius: 8
    };

    // Shared doughnut-chart configuration
    function createDoughnutChart(canvasId, labels, values, colors) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        new Chart(canvas, {
            type: "doughnut",
            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: colors,
                    borderColor: "#14203a",
                    borderWidth: 4,
                    hoverOffset: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: "72%",
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: tooltipOptions
                }
            }
        });
    }

    // 1. Pass vs Fail
    createDoughnutChart(
        "passFailChart",
        ["Passed", "Failed"],
        [reportData.passed, reportData.failed],
        ["#34d399", "#fb7185"]
    );

    // 2. Completion Overview
    createDoughnutChart(
        "completionChart",
        ["Completed", "Unfinished"],
        [reportData.completed, reportData.unfinished],
        ["#8b5cf6", "#38bdf8"]
    );

    // Shared bar chart configuration
    function createBarChart(canvasId, labels, values, label) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        new Chart(canvas, {
            type: "bar",
            data: {
                labels: labels,
                datasets: [{
                    label: label,
                    data: values,
                    backgroundColor: "rgba(139, 92, 246, 0.75)",
                    hoverBackgroundColor: "#a78bfa",
                    borderRadius: 7,
                    borderSkipped: false,
                    maxBarThickness: 45
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: "y",
                scales: {
                    x: {
                        beginAtZero: true,
                        max: 100,
                        grid: {
                            color: gridColor
                        },
                        ticks: {
                            callback: function (value) {
                                return value + "%";
                            }
                        }
                    },
                    y: {
                        grid: {
                            display: false
                        },
                        ticks: {
                            color: "#cbd5e1"
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        ...tooltipOptions,
                        callbacks: {
                            label: function (context) {
                                return " Average score: " + context.parsed.x + "%";
                            }
                        }
                    }
                }
            }
        });
    }

    // 3. Quiz Performance
    createBarChart(
        "quizPerformanceChart",
        reportData.quizzes.map(quiz => quiz.title),
        reportData.quizzes.map(quiz => quiz.average_score),
        "Average Score"
    );

    // 4. Category Performance
    createBarChart(
        "categoryPerformanceChart",
        reportData.categories.map(category => category.name),
        reportData.categories.map(category => category.average_score),
        "Average Score"
    );
});

