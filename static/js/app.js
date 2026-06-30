// API Base URL (empty for relative paths since frontend is served statically by backend)
const API_BASE = "";

// State management
let currentTab = "historical";
let debounceTimer = null;

// DOM Elements
const loadingOverlay = document.getElementById("loading");

// Sliders and Displays
const sliders = {
    investment: { el: document.getElementById("slider-investment"), display: document.getElementById("val-investment"), type: "currency" },
    marketing: { el: document.getElementById("slider-marketing"), display: document.getElementById("val-marketing"), type: "currency" },
    fixed: { el: document.getElementById("slider-fixed"), display: document.getElementById("val-fixed"), type: "currency" },
    arpu: { el: document.getElementById("slider-arpu"), display: document.getElementById("val-arpu"), type: "currency" },
    growth: { el: document.getElementById("slider-growth"), display: document.getElementById("val-growth"), type: "percent" },
    churn: { el: document.getElementById("slider-churn"), display: document.getElementById("val-churn"), type: "percent" },
    discount: { el: document.getElementById("slider-discount"), display: document.getElementById("val-discount"), type: "percent" }
};

/**
 * Switch tabs between Historical and Simulator
 */
function switchTab(tabId) {
    currentTab = tabId;
    
    // Toggle active state on buttons
    document.getElementById("btn-historical").classList.toggle("active", tabId === 'historical');
    document.getElementById("btn-simulator").classList.toggle("active", tabId === 'simulator');
    
    // Toggle content visibility
    document.getElementById("tab-historical-content").classList.toggle("active-content", tabId === 'historical');
    document.getElementById("tab-simulator-content").classList.toggle("active-content", tabId === 'simulator');
    
    // Update Header titles
    const titleEl = document.getElementById("tab-title");
    const subtitleEl = document.getElementById("tab-subtitle");
    
    if (tabId === 'historical') {
        titleEl.textContent = "Historial de Métricas SaaS";
        subtitleEl.textContent = "Resumen del rendimiento financiero real del último año operativo.";
        loadHistoricalData();
    } else {
        titleEl.textContent = "Simulador & Proyección de Inversiones";
        subtitleEl.textContent = "Simula escenarios de expansión analizando el VAN, la TIR y el Retorno de Inversión (ADE).";
        triggerSimulation();
    }
}

/**
 * Format currency and percentages utility
 */
function formatValue(value, type) {
    if (type === "currency") {
        return new Intl.NumberFormat('es-ES', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0 }).format(value);
    }
    if (type === "percent") {
        return `${value}%`;
    }
    return value;
}

/**
 * Show/Hide loading overlay
 */
function toggleLoading(show) {
    if (show) {
        loadingOverlay.classList.add("active");
    } else {
        loadingOverlay.classList.remove("active");
    }
}

/**
 * Fetch and populate Historical Data
 */
async function loadHistoricalData() {
    toggleLoading(true);
    try {
        const response = await fetch(`${API_BASE}/api/metrics`);
        if (!response.ok) {
            throw new Error("Error fetching metrics");
        }
        
        const data = await response.json();
        
        // 1. Update Cards
        const latest = data.monthly[data.monthly.length - 1];
        const summary = data.summary;
        
        document.getElementById("h-mrr").textContent = formatValue(summary.current_mrr, "currency");
        document.getElementById("h-arr").textContent = formatValue(summary.current_arr, "currency");
        document.getElementById("h-customers").textContent = latest.active_customers;
        document.getElementById("h-churn").textContent = `${(summary.avg_churn_rate_3m * 100).toFixed(2)}%`;
        document.getElementById("h-cac").textContent = formatValue(summary.avg_cac_3m, "currency");
        document.getElementById("h-ltv").textContent = formatValue(summary.latest_ltv, "currency");
        document.getElementById("h-ltv-cac-ratio").innerHTML = `Ratio LTV:CAC: <strong class="${summary.latest_ltv_cac_ratio >= 3 ? 'text-green' : 'text-orange'}">${summary.latest_ltv_cac_ratio.toFixed(2)}x</strong>`;
        document.getElementById("h-break-even").textContent = `${summary.latest_break_even_customers} cl.`;
        
        // 2. Render Charts
        const months = data.monthly.map(m => m.month);
        const mrrValues = data.monthly.map(m => m.mrr);
        const customerCounts = data.monthly.map(m => m.active_customers);
        
        const revenues = data.monthly.map(m => m.mrr);
        const marketingCosts = data.monthly.map(m => m.marketing_spend);
        const fixedCosts = data.monthly.map(m => m.fixed_costs);
        
        renderHistoricalGrowthChart(months, mrrValues, customerCounts);
        renderHistoricalMarginsChart(months, revenues, marketingCosts, fixedCosts);
        
        // 3. Render Cohort Heatmap
        renderCohortHeatmap(data.cohorts);
        
    } catch (error) {
        console.error("Error loading historical metrics:", error);
        alert("Ocurrió un error al intentar consultar los datos financieros.");
    } finally {
        toggleLoading(false);
    }
}

/**
 * Render Cohort retention heatmap
 */
function renderCohortHeatmap(cohorts) {
    const table = document.getElementById("cohort-heatmap");
    table.innerHTML = "";
    
    if (!cohorts || cohorts.length === 0) return;
    
    // Find max length of retention to draw appropriate header columns
    const maxMonths = Math.max(...cohorts.map(c => c.retention.length));
    
    // 1. Create table header
    const thead = document.createElement("thead");
    const headerRow = document.createElement("tr");
    
    const thCohort = document.createElement("th");
    thCohort.textContent = "Cohorte";
    headerRow.appendChild(thCohort);
    
    const thSize = document.createElement("th");
    thSize.textContent = "Tamaño";
    headerRow.appendChild(thSize);
    
    for (let i = 0; i < maxMonths; i++) {
        const thMonth = document.createElement("th");
        thMonth.textContent = `M${i}`;
        headerRow.appendChild(thMonth);
    }
    
    thead.appendChild(headerRow);
    table.appendChild(thead);
    
    // 2. Create table body
    const tbody = document.createElement("tbody");
    
    cohorts.forEach(c => {
        const row = document.createElement("tr");
        
        // Cohort name (Month YYYY-MM)
        const tdCohort = document.createElement("td");
        tdCohort.className = "cohort-month";
        // Format YYYY-MM to nice text e.g. "Jul 2025"
        const date = new Date(c.cohort_month + "-02"); // avoid timezone day shift
        const formattedCohort = date.toLocaleDateString('es-ES', { month: 'short', year: 'numeric' });
        tdCohort.textContent = formattedCohort.charAt(0).toUpperCase() + formattedCohort.slice(1);
        row.appendChild(tdCohort);
        
        // Cohort size
        const tdSize = document.createElement("td");
        tdSize.className = "cohort-size";
        tdSize.textContent = `${c.cohort_size} cl.`;
        row.appendChild(tdSize);
        
        // Retention rates
        for (let i = 0; i < maxMonths; i++) {
            const tdRet = document.createElement("td");
            
            if (i < c.retention.length) {
                const pct = c.retention[i];
                tdRet.textContent = `${pct.toFixed(0)}%`;
                
                // Color formatting based on retention percentage (classic SaaS Green Heatmap)
                // Range 0 to 100% mapped to opacity of primary green color
                const opacity = Math.max(0.05, pct / 100);
                tdRet.style.backgroundColor = `rgba(16, 185, 129, ${opacity * 0.7})`;
                tdRet.style.color = opacity > 0.55 ? '#ffffff' : 'hsl(215, 15%, 85%)';
            } else {
                tdRet.textContent = "-";
                tdRet.style.backgroundColor = "transparent";
            }
            
            row.appendChild(tdRet);
        }
        
        tbody.appendChild(row);
    });
    
    table.appendChild(tbody);
}

/**
 * Debounce simulation endpoint requests to avoid spamming the backend when dragging sliders
 */
function triggerSimulation() {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(runSimulation, 150);
}

/**
 * Post parameters to backend and refresh simulator view
 */
async function runSimulation() {
    const input = {
        initial_investment: parseFloat(sliders.investment.el.value),
        monthly_marketing_spend: parseFloat(sliders.marketing.el.value),
        fixed_costs: parseFloat(sliders.fixed.el.value),
        arpu: parseFloat(sliders.arpu.el.value),
        expected_growth_rate: parseFloat(sliders.growth.el.value) / 100.0,
        churn_rate: parseFloat(sliders.churn.el.value) / 100.0,
        discount_rate: parseFloat(sliders.discount.el.value) / 100.0
    };
    
    try {
        const response = await fetch(`${API_BASE}/api/simulate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(input)
        });
        
        if (!response.ok) {
            throw new Error("Simulation failed");
        }
        
        const data = await response.json();
        
        // 1. Update Valuation Summary Cards
        const cardNpv = document.getElementById("card-npv");
        const npvVal = document.getElementById("sim-npv");
        const npvStatus = document.getElementById("sim-npv-status");
        
        npvVal.textContent = formatValue(data.npv, "currency");
        
        if (data.is_profitable) {
            cardNpv.className = "val-card profitable";
            npvStatus.innerHTML = `<i class="fa-solid fa-circle-check"></i> Proyecto Viable`;
        } else {
            cardNpv.className = "val-card unprofitable";
            npvStatus.innerHTML = `<i class="fa-solid fa-circle-xmark"></i> No Viable`;
        }
        
        // Update IRR (TIR)
        const cardIrr = document.getElementById("card-irr");
        const irrVal = document.getElementById("sim-irr");
        const irrStatus = document.getElementById("sim-irr-status");
        
        if (data.irr !== null) {
            const irrPercent = (data.irr * 100).toFixed(2);
            irrVal.textContent = `${irrPercent}%`;
            
            // Compare IRR with discount rate (WACC) to assess profitability
            const waccPercent = parseFloat(sliders.discount.el.value);
            if (irrPercent > waccPercent) {
                cardIrr.className = "val-card profitable";
                irrStatus.textContent = `TIR > WACC (${waccPercent}%)`;
            } else {
                cardIrr.className = "val-card unprofitable";
                irrStatus.textContent = `TIR < WACC (${waccPercent}%)`;
            }
        } else {
            irrVal.textContent = "N/A";
            cardIrr.className = "val-card";
            irrStatus.textContent = "No converge (TIR < 0)";
        }
        
        // Update Payback Period
        document.getElementById("sim-payback").textContent = data.payback_period !== null ? `Mes ${data.payback_period}` : "Sin retorno";
        
        // Update Break-Even customers
        document.getElementById("sim-break-even").textContent = `${data.break_even_customers} cl.`;
        
        // 2. Render forecast chart
        const months = data.monthly_forecast.map(m => m.month);
        const netFlows = data.monthly_forecast.map(m => m.net_cash_flow);
        const cumulativeCash = data.monthly_forecast.map(m => m.cumulative_cash);
        
        renderSimulationChart(months, netFlows, cumulativeCash);
        
        // 3. Populate simulation details table
        const tbody = document.getElementById("simulation-table-body");
        tbody.innerHTML = "";
        
        data.monthly_forecast.forEach(row => {
            const tr = document.createElement("tr");
            
            tr.innerHTML = `
                <td>Mes ${row.month}</td>
                <td>+${row.new_customers}</td>
                <td>${row.active_customers}</td>
                <td>${formatValue(row.mrr, "currency")}</td>
                <td>${formatValue(row.costs, "currency")}</td>
                <td class="${row.net_cash_flow >= 0 ? 'text-green' : 'text-red'}">${row.net_cash_flow >= 0 ? '+' : ''}${formatValue(row.net_cash_flow, "currency")}</td>
                <td class="${row.cumulative_cash >= 0 ? 'text-green' : 'text-muted'}">${formatValue(row.cumulative_cash, "currency")}</td>
            `;
            
            tbody.appendChild(tr);
        });
        
    } catch (error) {
        console.error("Error executing simulation:", error);
    }
}

/**
 * Initialize Sliders event listeners
 */
function initSliders() {
    Object.keys(sliders).forEach(key => {
        const slider = sliders[key];
        
        // Update display text immediately during sliding
        slider.el.addEventListener("input", () => {
            let val = slider.el.value;
            if (key === "investment") {
                slider.display.textContent = `$${parseInt(val).toLocaleString('es-ES')}`;
            } else if (key === "marketing" || key === "fixed" || key === "arpu") {
                slider.display.textContent = `$${parseInt(val).toLocaleString('es-ES')}`;
            } else if (key === "growth" || key === "discount" || key === "churn") {
                slider.display.textContent = `${val}%`;
            }
            
            // Recalculate simulation with new inputs
            triggerSimulation();
        });
    });
}

// Initial Bootstrap on Page Load
window.addEventListener("DOMContentLoaded", () => {
    initSliders();
    switchTab("historical");
});
