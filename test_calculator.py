import pytest
from calculator import calculate_npv, calculate_irr, calculate_saas_metrics

def test_calculate_npv():
    # Setup standard values
    # Initial investment of $10,000, 12 months of $1,000 cash flows, discount rate 10%
    initial = 10000.0
    cash_flows = [1000.0] * 12
    discount_rate = 0.10
    
    npv = calculate_npv(initial, cash_flows, discount_rate)
    # With 10% annual discount rate, monthly rate is (1.10)^(1/12) - 1 ~ 0.007974
    # NPV should be positive and around $1,391.80
    assert npv > 0
    assert abs(npv - 1391.80) < 50.0

def test_calculate_irr():
    initial = 10000.0
    # Positive return case
    cash_flows = [1000.0] * 12
    irr = calculate_irr(initial, cash_flows)
    assert irr is not None
    assert irr > 0.0
    
    # Check with cash flows that never recover the investment
    cash_flows_bad = [100.0] * 12
    irr_bad = calculate_irr(initial, cash_flows_bad)
    assert irr_bad is None or irr_bad < 0

def test_calculate_saas_metrics():
    # Mock data for two months
    customers = [
        # Customer 1 signed up in July 2025, active
        {
            "signup_date": "2025-07-01",
            "cancel_date": None,
            "monthly_price": 50.0,
            "status": "active",
            "acquisition_channel": "Google Ads"
        },
        # Customer 2 signed up in July 2025, cancelled in August 2025
        {
            "signup_date": "2025-07-15",
            "cancel_date": "2025-08-10",
            "monthly_price": 100.0,
            "status": "cancelled",
            "acquisition_channel": "Organic"
        },
        # Customer 3 signed up in August 2025, active
        {
            "signup_date": "2025-08-05",
            "cancel_date": None,
            "monthly_price": 50.0,
            "status": "active",
            "acquisition_channel": "Organic"
        }
    ]
    
    finances = [
        {"month": "2025-07", "marketing_spend": 200.0, "fixed_costs": 500.0},
        {"month": "2025-08", "marketing_spend": 300.0, "fixed_costs": 500.0}
    ]
    
    result = calculate_saas_metrics(customers, finances)
    assert "monthly" in result
    assert "summary" in result
    
    monthly = result["monthly"]
    assert len(monthly) == 2
    
    # July 2025 metrics
    july = monthly[0]
    assert july["month"] == "2025-07"
    assert july["active_customers"] == 2  # Customer 1 and 2
    assert july["new_customers"] == 2
    assert july["mrr"] == 150.0
    assert july["cac"] == 100.0  # 200 marketing spend / 2 new customers
    assert july["churn_rate"] == 0.0 # No previous month, so 0 churn
    
    # August 2025 metrics
    august = monthly[1]
    assert august["month"] == "2025-08"
    assert august["active_customers"] == 3  # Customer 1, 2, and 3 (Customer 2 active until cancelled)
    assert august["new_customers"] == 1  # Customer 3
    assert august["churned_customers"] == 1  # Customer 2
    # Churn rate: 1 churned / 2 active in July = 50%
    assert august["churn_rate"] == 0.50
    assert august["cac"] == 300.0  # 300 spend / 1 new customer
    assert august["mrr"] == 200.0  # 50 + 100 + 50
    assert "cohorts" in result
    assert len(result["cohorts"]) == 2  # Cohorts for 2025-07 and 2025-08

def test_calculate_cohorts():
    from calculator import calculate_cohorts
    
    customers = [
        # Cohort 2025-07 (2 customers)
        {"signup_date": "2025-07-05", "cancel_date": None},
        {"signup_date": "2025-07-10", "cancel_date": "2025-08-15"}, # cancels month 1
        
        # Cohort 2025-08 (1 customer)
        {"signup_date": "2025-08-01", "cancel_date": None}
    ]
    
    cohorts = calculate_cohorts(customers)
    assert len(cohorts) == 2
    
    # 2025-07 cohort check
    c1 = cohorts[0]
    assert c1["cohort_month"] == "2025-07"
    assert c1["cohort_size"] == 2
    # Month 0: 2 active -> 100.0%
    # Month 1 (August): 2 active -> 100.0%
    assert c1["retention"] == [100.0, 100.0]

