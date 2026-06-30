// Global chart instances to destroy them before re-drawing (prevents canvas hover glitches)
let growthChartInstance = null;
let marginsChartInstance = null;
let simulationChartInstance = null;

// Common chart options for the dark theme
const chartDefaults = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            labels: {
                color: 'hsl(215, 15%, 70%)',
                font: {
                    family: 'Outfit',
                    size: 11
                }
            }
        },
        tooltip: {
            backgroundColor: 'rgba(15, 23, 42, 0.95)',
            titleColor: '#fff',
            bodyColor: '#fff',
            titleFont: { family: 'Outfit', weight: 'bold' },
            bodyFont: { family: 'Outfit' },
            borderColor: 'rgba(255, 255, 255, 0.1)',
            borderWidth: 1,
            padding: 10
        }
    },
    scales: {
        x: {
            grid: {
                color: 'rgba(255, 255, 255, 0.03)',
                borderColor: 'rgba(255, 255, 255, 0.05)'
            },
            ticks: {
                color: 'hsl(215, 15%, 50%)',
                font: { family: 'Outfit', size: 10 }
            }
        },
        y: {
            grid: {
                color: 'rgba(255, 255, 255, 0.03)',
                borderColor: 'rgba(255, 255, 255, 0.05)'
            },
            ticks: {
                color: 'hsl(215, 15%, 50%)',
                font: { family: 'Outfit', size: 10 }
            }
        }
    }
};

/**
 * Renders the Historical growth chart (Double axis: MRR on left, Customers on right)
 */
function renderHistoricalGrowthChart(months, mrrValues, customerCounts) {
    const ctx = document.getElementById('historicalGrowthChart').getContext('2d');
    
    if (growthChartInstance) {
        growthChartInstance.destroy();
    }
    
    growthChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: months,
            datasets: [
                {
                    label: 'MRR ($)',
                    data: mrrValues,
                    borderColor: 'hsl(230, 85%, 62%)',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.3,
                    yAxisID: 'y'
                },
                {
                    label: 'Clientes Activos',
                    data: customerCounts,
                    borderColor: 'hsl(200, 85%, 50%)',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    borderDash: [5, 5],
                    pointStyle: 'circle',
                    pointRadius: 4,
                    tension: 0.3,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            ...chartDefaults,
            scales: {
                x: chartDefaults.scales.x,
                y: {
                    ...chartDefaults.scales.y,
                    title: {
                        display: true,
                        text: 'Ingreso Recurrente ($)',
                        color: 'hsl(215, 15%, 70%)',
                        font: { family: 'Outfit', size: 11 }
                    }
                },
                y1: {
                    position: 'right',
                    grid: { drawOnChartArea: false },
                    ticks: {
                        color: 'hsl(200, 85%, 50%)',
                        font: { family: 'Outfit', size: 10 }
                    },
                    title: {
                        display: true,
                        text: 'Número de Suscriptores',
                        color: 'hsl(200, 85%, 50%)',
                        font: { family: 'Outfit', size: 11 }
                    }
                }
            }
        }
    });
}

/**
 * Renders the Historical revenue vs cost chart (Stacked/Grouped Bars)
 */
function renderHistoricalMarginsChart(months, revenues, marketingCosts, fixedCosts) {
    const ctx = document.getElementById('historicalMarginsChart').getContext('2d');
    
    if (marginsChartInstance) {
        marginsChartInstance.destroy();
    }
    
    marginsChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: months,
            datasets: [
                {
                    label: 'Ingresos (MRR)',
                    data: revenues,
                    backgroundColor: 'rgba(16, 185, 129, 0.65)',
                    borderColor: 'hsl(150, 80%, 43%)',
                    borderWidth: 1,
                    order: 1
                },
                {
                    label: 'Costes Fijos ($)',
                    data: fixedCosts,
                    backgroundColor: 'rgba(239, 68, 68, 0.45)',
                    borderColor: 'rgba(239, 68, 68, 0.7)',
                    borderWidth: 1,
                    stack: 'costs',
                    order: 2
                },
                {
                    label: 'Marketing ($)',
                    data: marketingCosts,
                    backgroundColor: 'rgba(168, 85, 247, 0.45)',
                    borderColor: 'rgba(168, 85, 247, 0.7)',
                    borderWidth: 1,
                    stack: 'costs',
                    order: 2
                }
            ]
        },
        options: {
            ...chartDefaults,
            scales: {
                x: chartDefaults.scales.x,
                y: {
                    ...chartDefaults.scales.y,
                    stacked: false,
                    title: {
                        display: true,
                        text: 'Dólares ($)',
                        color: 'hsl(215, 15%, 70%)',
                        font: { family: 'Outfit', size: 11 }
                    }
                }
            }
        }
    });
}

/**
 * Renders the Simulator forecasting chart (Bars: Net Cash Flow, Line: Cumulative Cash)
 */
function renderSimulationChart(months, netFlows, cumulativeCash) {
    const ctx = document.getElementById('simulationChart').getContext('2d');
    
    if (simulationChartInstance) {
        simulationChartInstance.destroy();
    }
    
    simulationChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: months.map(m => `Mes ${m}`),
            datasets: [
                {
                    type: 'bar',
                    label: 'Flujo Neto Mensual ($)',
                    data: netFlows,
                    backgroundColor: netFlows.map(val => val >= 0 ? 'rgba(16, 185, 129, 0.55)' : 'rgba(239, 68, 68, 0.55)'),
                    borderColor: netFlows.map(val => val >= 0 ? 'hsl(150, 80%, 43%)' : 'hsl(355, 75%, 50%)'),
                    borderWidth: 1,
                    yAxisID: 'y'
                },
                {
                    type: 'line',
                    label: 'Caja Acumulada ($)',
                    data: cumulativeCash,
                    borderColor: 'hsl(25, 85%, 55%)',
                    backgroundColor: 'transparent',
                    borderWidth: 3,
                    pointBackgroundColor: 'hsl(25, 85%, 55%)',
                    tension: 0.2,
                    yAxisID: 'y'
                }
            ]
        },
        options: {
            ...chartDefaults,
            scales: {
                x: chartDefaults.scales.x,
                y: {
                    ...chartDefaults.scales.y,
                    title: {
                        display: true,
                        text: 'Caja ($)',
                        color: 'hsl(215, 15%, 70%)',
                        font: { family: 'Outfit', size: 11 }
                    }
                }
            }
        }
    });
}
