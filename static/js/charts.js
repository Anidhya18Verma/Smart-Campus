// ===============================
// SMART CAMPUS RISK CHART
// ===============================

document.addEventListener("DOMContentLoaded", function () {

    const chartCanvas = document.getElementById("riskChart");

    if (!chartCanvas) return;  // Only run if chart exists

    const critical = parseInt(chartCanvas.dataset.critical) || 0;
    const moderate = parseInt(chartCanvas.dataset.moderate) || 0;
    const low = parseInt(chartCanvas.dataset.low) || 0;

    const ctx = chartCanvas.getContext("2d");

    new Chart(ctx, {
        type: "pie",
        data: {
            labels: ["Critical", "Moderate", "Low"],
            datasets: [{
                data: [critical, moderate, low],
                backgroundColor: [
                    "#ff4d4d",
                    "#ffb84d",
                    "#4CAF50"
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            animation: {
                animateRotate: true,
                animateScale: true
            },
            plugins: {
                legend: {
                    labels: {
                        color: "#ffffff",
                        font: {
                            size: 14
                        }
                    }
                }
            }
        }
    });

});