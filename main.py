import os
from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Dict, Any, List

from database import engine, get_db, Base
from models import Customer, MonthlyFinance
from schemas import SimulationInput, SimulationResult, SimulationMonthResult
from calculator import calculate_saas_metrics, calculate_npv, calculate_irr
from populate_db import generate_mock_data

# Initialize DB tables
Base.metadata.create_all(bind=engine)

# Populate database if empty
generate_mock_data()

app = FastAPI(
    title="FinPulse API",
    description="Backend de analítica financiera y simulación para empresas SaaS",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/metrics")
def get_metrics(db: Session = Depends(get_db)):
    """
    Fetches raw customers and finances from the database and returns
    calculated historical SaaS metrics.
    """
    customers_db = db.query(Customer).all()
    finances_db = db.query(MonthlyFinance).all()
    
    customers = [
        {
            "signup_date": c.signup_date,
            "cancel_date": c.cancel_date,
            "monthly_price": c.monthly_price,
            "status": c.status,
            "acquisition_channel": c.acquisition_channel
        }
        for c in customers_db
    ]
    
    finances = [
        {
            "month": f.month,
            "marketing_spend": f.marketing_spend,
            "fixed_costs": f.fixed_costs
        }
        for f in finances_db
    ]
    
    if not customers or not finances:
        raise HTTPException(status_code=404, detail="No hay datos suficientes en la base de datos.")
        
    metrics = calculate_saas_metrics(customers, finances)
    return metrics

@app.post("/api/simulate", response_model=SimulationResult)
def simulate_project(input_data: SimulationInput):
    """
    Runs a 12-month business forecast and investment evaluation (VAN/TIR).
    """
    # Assumptions:
    # 1. CAC (Customer Acquisition Cost) is assumed to be $100 for the initial marketing campaign
    # 2. Initial customers acquired in Month 1 = Initial Investment / 100
    # 3. Monthly marketing spend also acquires customers: monthly_marketing_spend / 100
    # 4. Each month, new customers grow by expected_growth_rate
    # 5. Customers churn at the churn_rate
    
    cac_assumed = 100.0
    initial_investment = input_data.initial_investment
    marketing_spend = input_data.monthly_marketing_spend
    fixed_costs = input_data.fixed_costs
    arpu = input_data.arpu
    growth_rate = input_data.expected_growth_rate
    churn = input_data.churn_rate
    discount_rate = input_data.discount_rate
    
    monthly_forecast = []
    active_customers = 0
    cumulative_cash = -initial_investment
    
    cash_flows = []
    payback_period = None
    
    # Month 1 is the first operational month
    for t in range(1, 13):
        # Customers from initial investment boost (only in month 1)
        initial_boost = (initial_investment / cac_assumed) if t == 1 else 0.0
        
        # New customers from monthly marketing spend, growing over time
        new_from_marketing = (marketing_spend / cac_assumed) * ((1 + growth_rate) ** (t - 1))
        new_customers = int(initial_boost + new_from_marketing)
        
        # Churned customers from the existing pool
        churned_customers = int(active_customers * churn)
        
        # Update active customer pool
        active_customers = active_customers - churned_customers + new_customers
        
        # Financials
        mrr = active_customers * arpu
        total_monthly_costs = fixed_costs + marketing_spend
        net_cash_flow = mrr - total_monthly_costs
        
        cumulative_cash += net_cash_flow
        cash_flows.append(net_cash_flow)
        
        # Check payback period
        if cumulative_cash >= 0 and payback_period is None:
            payback_period = t
            
        monthly_forecast.append(
            SimulationMonthResult(
                month=t,
                new_customers=new_customers,
                churned_customers=churned_customers,
                active_customers=active_customers,
                mrr=round(mrr, 2),
                costs=round(total_monthly_costs, 2),
                net_cash_flow=round(net_cash_flow, 2),
                cumulative_cash=round(cumulative_cash, 2)
            )
        )
        
    # Calculate NPV and IRR
    npv = calculate_npv(initial_investment, cash_flows, discount_rate)
    irr = calculate_irr(initial_investment, cash_flows)
    
    # Calculate Break-Even customers for the simulated project
    # Break-even = Total monthly costs / ARPU
    total_costs_sim = fixed_costs + marketing_spend
    break_even_customers = int(total_costs_sim / arpu) if arpu > 0 else 0
    
    return SimulationResult(
        monthly_forecast=monthly_forecast,
        npv=round(npv, 2),
        irr=round(irr, 4) if irr is not None else None,
        break_even_customers=break_even_customers,
        payback_period=payback_period,
        is_profitable=npv > 0
    )

# Mount the static files directory for frontend
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
else:
    # Fallback to prevent startup crash if static dir is created after start
    print(f"Warning: Static directory '{static_dir}' not found. Mount it after creating static files.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

