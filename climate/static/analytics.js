// Analytics Dashboard JavaScript
// This file contains all chart initialization and interaction logic for the analytics dashboard
// Data (RAW_DATA and DIST_DATA) is injected via the Django template in analytics.html

// Chart Engine Storage
let chartEngine = {};

// Initialize Charts
function init() {
    console.log("🚀 Analytics Engine: Initializing...");

    if (typeof Chart === 'undefined') {
        console.error("❌ Chart.js library not loaded!");
        return;
    }

    try {
        // Global Chart.js Configuration
        Chart.defaults.color = '#94a3b8';
        Chart.defaults.font.family = "'Inter', sans-serif";
        Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(15, 23, 42, 0.95)';
        Chart.defaults.plugins.tooltip.borderColor = 'rgba(255,255,255,0.1)';
        Chart.defaults.plugins.tooltip.borderWidth = 1;
        Chart.defaults.plugins.tooltip.padding = 12;
        Chart.defaults.plugins.tooltip.cornerRadius = 8;

        const baseOptions = {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    labels: { boxWidth: 10, usePointStyle: true, padding: 15, font: { size: 11, weight: '600' } }
                }
            },
            scales: {
                x: { grid: { display: false }, ticks: { font: { size: 10 } } },
                y: { grid: { color: 'rgba(255, 255, 255, 0.05)' }, border: { display: false }, ticks: { font: { size: 10 } }, beginAtZero: true }
            }
        };

        const resColors = { 'Highly Suitable': '#10b981', 'Moderate': '#f59e0b', 'Unsuitable': '#ef4444' };

        // 1. Suitability Dynamics (Line Chart as requested)
        const ctx1 = document.getElementById('impactIntelligence').getContext('2d');
        chartEngine.impact = new Chart(ctx1, {
            type: 'line',
            data: {
                labels: RAW_DATA.daily.labels,
                datasets: [
                    {
                        label: 'Highly Suitable',
                        data: RAW_DATA.daily.highly_suitable,
                        borderColor: resColors['Highly Suitable'],
                        backgroundColor: 'rgba(16, 185, 129, 0.1)',
                        fill: true,
                        tension: 0.4,
                        pointRadius: 4
                    },
                    {
                        label: 'Moderate',
                        data: RAW_DATA.daily.moderate,
                        borderColor: resColors['Moderate'],
                        backgroundColor: 'rgba(245, 158, 11, 0.1)',
                        fill: true,
                        tension: 0.4,
                        pointRadius: 4
                    },
                    {
                        label: 'Unsuitable',
                        data: RAW_DATA.daily.unsuitable,
                        borderColor: resColors['Unsuitable'],
                        backgroundColor: 'rgba(239, 68, 68, 0.1)',
                        fill: true,
                        tension: 0.4,
                        pointRadius: 4
                    }
                ]
            },
            options: {
                ...baseOptions,
                plugins: {
                    ...baseOptions.plugins,
                    tooltip: {
                        callbacks: {
                            title: (items) => `Period: ${items[0].label}`,
                            label: (context) => `${context.dataset.label}: ${context.parsed.y} simulations`
                        }
                    }
                }
            }
        });

        // 2. Outcome Distribution (Doughnut)
        chartEngine.dist = new Chart(document.getElementById('distributionIntelligence'), {
            type: 'doughnut',
            data: {
                labels: DIST_DATA.labels,
                datasets: [{
                    data: DIST_DATA.counts,
                    backgroundColor: DIST_DATA.labels.map(l => resColors[l] || '#1e293b'),
                    borderWidth: 4,
                    borderColor: '#0f172a',
                    hoverOffset: 15
                }]
            },
            options: {
                ...baseOptions,
                cutout: '70%',
                plugins: {
                    ...baseOptions.plugins,
                    legend: { position: 'bottom' }
                },
                scales: { x: { display: false }, y: { display: false } }
            }
        });

        // 3. Risk Exposure (Bar Chart)
        const ctxVuln = document.getElementById('vulnerabilityIntelligence').getContext('2d');
        const gradVuln = ctxVuln.createLinearGradient(0, 0, 0, 300);
        gradVuln.addColorStop(0, '#ef4444');
        gradVuln.addColorStop(1, '#f59e0b');

        chartEngine.vuln = new Chart(ctxVuln, {
            type: 'bar',
            data: {
                labels: RAW_DATA.daily.labels,
                datasets: [{
                    label: 'Risk %',
                    data: RAW_DATA.daily.vulns,
                    backgroundColor: gradVuln,
                    borderRadius: 8
                }]
            },
            options: {
                ...baseOptions,
                scales: {
                    y: { ...baseOptions.scales.y, max: 100 }
                },
                plugins: {
                    ...baseOptions.plugins,
                    legend: { display: false }
                }
            }
        });

        // 4. Environmental Drivers (Multi-dataset Bar for comparison)
        chartEngine.driver = new Chart(document.getElementById('driverIntelligence'), {
            type: 'bar',
            data: {
                labels: RAW_DATA.daily.labels,
                datasets: [
                    {
                        label: 'Temp (°C)',
                        data: RAW_DATA.daily.temps,
                        backgroundColor: '#ef4444',
                        borderRadius: 4
                    },
                    {
                        label: 'Rain (cm)',
                        data: RAW_DATA.daily.rain.map(r => r * 0.1),
                        backgroundColor: '#3b82f6',
                        borderRadius: 4
                    },
                    {
                        label: 'Soil (%)',
                        data: RAW_DATA.daily.soil.map(s => s * 100),
                        backgroundColor: '#10b981',
                        borderRadius: 4
                    }
                ]
            },
            options: {
                ...baseOptions,
                scales: {
                    x: { ...baseOptions.scales.x, stacked: false }
                }
            }
        });

        console.log("✅ All charts initialized successfully!");

    } catch (error) {
        console.error("❌ Chart initialization failed:", error);
    }
}

function updateEngine(e, period) {
    if (!chartEngine.impact) {
        console.warn("Update attempted before initialization.");
        return;
    }

    document.querySelectorAll('.sel-btn').forEach(b => b.classList.remove('active'));
    if (e) e.currentTarget.classList.add('active');

    const d = RAW_DATA[period];
    if (!d) {
        console.error("No data found for period:", period);
        return;
    }

    chartEngine.impact.data.labels = d.labels;
    chartEngine.impact.data.datasets[0].data = d.highly_suitable;
    chartEngine.impact.data.datasets[1].data = d.moderate;
    chartEngine.impact.data.datasets[2].data = d.unsuitable;
    chartEngine.impact.update();

    chartEngine.vuln.data.labels = d.labels;
    chartEngine.vuln.data.datasets[0].data = d.vulns;
    chartEngine.vuln.update();

    chartEngine.driver.data.labels = d.labels;
    chartEngine.driver.data.datasets[0].data = d.temps;
    chartEngine.driver.data.datasets[1].data = d.rain.map(r => r * 0.1);
    chartEngine.driver.data.datasets[2].data = d.soil.map(s => s * 100);
    chartEngine.driver.update();
}

function exportChart(chartId, filename) {
    const chart = chartEngine[chartId];
    if (!chart) return;
    const link = document.createElement('a');
    link.download = `${filename}_export.png`;
    link.href = chart.toBase64Image();
    link.click();
}

// Safer initialization trigger
function bootstrap() {
    if (typeof RAW_DATA === 'undefined') {
        console.warn("Analytics data not yet available. Retrying...");
        setTimeout(bootstrap, 100);
        return;
    }
    init();
}

if (document.readyState === 'complete') {
    bootstrap();
} else {
    window.addEventListener('load', bootstrap);
}
