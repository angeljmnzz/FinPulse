from typing import List, Dict, Any, Optional

def calculate_npv(initial_investment: float, cash_flows: List[float], annual_discount_rate: float) -> float:
    """
    Calculates the Net Present Value (Valor Actual Neto - VAN).
    annual_discount_rate is e.g. 0.10 for 10%.
    We convert the annual discount rate to a monthly rate: (1 + r_annual)^(1/12) - 1
    """
    monthly_rate = (1 + annual_discount_rate) ** (1 / 12) - 1
    npv = -initial_investment
    for t, cf in enumerate(cash_flows, start=1):
        npv += cf / ((1 + monthly_rate) ** t)
    return npv

def calculate_irr(initial_investment: float, cash_flows: List[float]) -> Optional[float]:
    """
    Calculates the Internal Rate of Return (Tasa Interna de Retorno - TIR)
    using the Bisection Method. Returns the annual IRR.
    If it doesn't converge or is mathematically invalid, returns None.
    """
    # Helper to calculate NPV with a specific monthly rate
    def npv_for_monthly_rate(m_rate: float) -> float:
        val = -initial_investment
        for t, cf in enumerate(cash_flows, start=1):
            val += cf / ((1 + m_rate) ** t)
        return val

    # We search for monthly rate between -0.99 (99% decrease) and 5.0 (500% increase per month)
    low = -0.99
    high = 5.0
    
    # Check if a solution exists in the range
    npv_low = npv_for_monthly_rate(low)
    npv_high = npv_for_monthly_rate(high)
    
    if npv_low * npv_high > 0:
        # No sign change, irr might be out of bounds or invalid
        return None

    # Bisection search
    for _ in range(100):
        mid = (low + high) / 2
        npv_mid = npv_for_monthly_rate(mid)
        if abs(npv_mid) < 1e-6:
            break
        if npv_low * npv_mid < 0:
            high = mid
        else:
            low = mid
            npv_low = npv_mid

    monthly_irr = (low + high) / 2
    # Convert monthly IRR back to annual IRR: (1 + r_monthly)^12 - 1
    annual_irr = (1 + monthly_irr) ** 12 - 1
    
    # Check if annual_irr is within reasonable bounds
    if annual_irr < -0.999 or annual_irr > 1000.0:
        return None
        
    return annual_irr

def calculate_saas_metrics(customers: List[Dict[str, Any]], finances: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Computes historical metrics for each month.
    customers: list of dicts with fields: signup_date, cancel_date, monthly_price, status, acquisition_channel
    finances: list of dicts with fields: month (YYYY-MM), marketing_spend, fixed_costs
    """
    # Sort finances by month chronologically
    finances_sorted = sorted(finances, key=lambda x: x["month"])
    months = [f["month"] for f in finances_sorted]
    
    monthly_metrics = []
    
    # Helper to check if customer was active in a given month (YYYY-MM)
    def is_active_in_month(cust: Dict[str, Any], target_month: str) -> bool:
        signup_m = cust["signup_date"][:7]
        if signup_m > target_month:
            return False
        if cust["cancel_date"]:
            cancel_m = cust["cancel_date"][:7]
            if cancel_m < target_month:
                return False
        return True

    # Helper to check if customer cancelled in a given month (YYYY-MM)
    def did_churn_in_month(cust: Dict[str, Any], target_month: str) -> bool:
        if not cust["cancel_date"]:
            return False
        return cust["cancel_date"][:7] == target_month

    # Helper to check if customer signed up in a given month (YYYY-MM)
    def did_signup_in_month(cust: Dict[str, Any], target_month: str) -> bool:
        return cust["signup_date"][:7] == target_month

    for idx, f in enumerate(finances_sorted):
        m = f["month"]
        marketing_spend = f["marketing_spend"]
        fixed_costs = f["fixed_costs"]
        
        # Get active customers
        active_custs = [c for c in customers if is_active_in_month(c, m)]
        active_count = len(active_custs)
        
        # Calculate MRR
        mrr = sum(c["monthly_price"] for c in active_custs)
        
        # New customers acquired
        new_custs = [c for c in customers if did_signup_in_month(c, m)]
        new_count = len(new_custs)
        
        # Churned customers
        churned_custs = [c for c in customers if did_churn_in_month(c, m)]
        churned_count = len(churned_custs)
        
        # Churn Rate: churned count / active count of PREVIOUS month
        prev_active_count = 0
        if idx > 0:
            prev_active_count = len([c for c in customers if is_active_in_month(c, months[idx-1])])
            
        churn_rate = 0.0
        if prev_active_count > 0:
            churn_rate = churned_count / prev_active_count
            
        # ARPU (Average Revenue Per User)
        arpu = 0.0
        if active_count > 0:
            arpu = mrr / active_count
            
        # CAC (Customer Acquisition Cost)
        cac = 0.0
        if new_count > 0:
            cac = marketing_spend / new_count
            
        # LTV (Lifetime Value)
        ltv = 0.0
        if churn_rate > 0:
            ltv = arpu / churn_rate
        elif active_count > 0:
            # Fallback if churn is 0%, assume 1% churn to avoid infinity
            ltv = arpu / 0.01
            
        # LTV:CAC Ratio
        ltv_cac_ratio = 0.0
        if cac > 0:
            ltv_cac_ratio = ltv / cac
            
        # Break-Even Number of Customers
        total_monthly_costs = fixed_costs + marketing_spend
        break_even_customers = 0
        if arpu > 0:
            break_even_customers = int(total_monthly_costs / arpu)
            
        # Burn Rate and Runway (assuming starting with e.g. $100,000 cash for simulation)
        net_margin = mrr - total_monthly_costs
        burn_rate = max(0.0, -net_margin)
        
        monthly_metrics.append({
            "month": m,
            "active_customers": active_count,
            "new_customers": new_count,
            "churned_customers": churned_count,
            "mrr": round(mrr, 2),
            "arr": round(mrr * 12, 2),
            "churn_rate": round(churn_rate, 4), # e.g. 0.0512
            "arpu": round(arpu, 2),
            "cac": round(cac, 2),
            "ltv": round(ltv, 2),
            "ltv_cac_ratio": round(ltv_cac_ratio, 2),
            "fixed_costs": fixed_costs,
            "marketing_spend": marketing_spend,
            "total_costs": total_monthly_costs,
            "net_margin": round(net_margin, 2),
            "burn_rate": round(burn_rate, 2),
            "break_even_customers": break_even_customers
        })
        
    return {
        "monthly": monthly_metrics,
        "summary": calculate_aggregated_summary(monthly_metrics),
        "cohorts": calculate_cohorts(customers)
    }

def calculate_cohorts(customers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Groups customers by signup month and calculates retention percentage
    for each month after signup.
    """
    signup_months = sorted(list(set(c["signup_date"][:7] for c in customers)))
    cohorts = []
    
    def get_month_index(month_str: str) -> int:
        y, m = map(int, month_str.split("-"))
        return y * 12 + m

    for s_month in signup_months:
        cohort_custs = [c for c in customers if c["signup_date"][:7] == s_month]
        cohort_size = len(cohort_custs)
        if cohort_size == 0:
            continue
            
        retention_percentages = []
        s_idx = get_month_index(s_month)
        
        # Determine the last month available in data to cap calculations
        all_dates = []
        for c in customers:
            all_dates.append(c["signup_date"][:7])
            if c["cancel_date"]:
                all_dates.append(c["cancel_date"][:7])
        last_month = max(all_dates)
        last_idx = get_month_index(last_month)
        
        max_months_to_track = min(12, last_idx - s_idx + 1)
        
        for k in range(max_months_to_track):
            target_idx = s_idx + k
            active_count = 0
            for c in cohort_custs:
                if c["cancel_date"]:
                    c_idx = get_month_index(c["cancel_date"][:7])
                    if c_idx >= target_idx:
                        active_count += 1
                else:
                    active_count += 1
            
            percentage = (active_count / cohort_size) * 100.0
            retention_percentages.append(round(percentage, 1))
            
        cohorts.append({
            "cohort_month": s_month,
            "cohort_size": cohort_size,
            "retention": retention_percentages
        })
        
    return cohorts


def calculate_aggregated_summary(monthly_metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calculates summary metrics using the most recent month data.
    """
    if not monthly_metrics:
        return {}
        
    latest = monthly_metrics[-1]
    
    # Calculate average churn rate over the last 3 months
    last_3_months = monthly_metrics[-3:] if len(monthly_metrics) >= 3 else monthly_metrics
    avg_churn = sum(m["churn_rate"] for m in last_3_months) / len(last_3_months)
    avg_cac = sum(m["cac"] for m in last_3_months) / len(last_3_months)
    
    return {
        "current_mrr": latest["mrr"],
        "current_arr": latest["arr"],
        "active_customers": latest["active_customers"],
        "latest_month": latest["month"],
        "avg_churn_rate_3m": round(avg_churn, 4),
        "avg_cac_3m": round(avg_cac, 2),
        "latest_ltv": latest["ltv"],
        "latest_ltv_cac_ratio": latest["ltv_cac_ratio"],
        "latest_break_even_customers": latest["break_even_customers"]
    }
