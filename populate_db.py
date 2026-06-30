import random
from datetime import datetime, timedelta
from database import engine, SessionLocal, Base
from models import Customer, MonthlyFinance

# Ensure database tables are created
Base.metadata.create_all(bind=engine)

def generate_mock_data():
    db = SessionLocal()
    
    # Check if database is already populated
    if db.query(Customer).count() > 0:
        print("Database already populated.")
        db.close()
        return

    print("Generating realistic SaaS financial data...")

    # Configuration for the simulation
    months = [
        "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12",
        "2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"
    ]
    
    plans = {
        "Basic": {"price": 29.0, "weight": 0.60},
        "Pro": {"price": 79.0, "weight": 0.30},
        "Enterprise": {"price": 249.0, "weight": 0.10}
    }
    
    channels = ["Google Ads", "Organic", "LinkedIn", "Referral"]
    channel_weights = [0.4, 0.3, 0.2, 0.1]

    random.seed(42)  # For reproducible results

    # 1. Populate MonthlyFinances
    # Marketing spend increases over time, fixed costs are relatively stable (representing growth)
    for i, month_str in enumerate(months):
        marketing_spend = 3000.0 + i * 400.0 + random.randint(-500, 500)
        fixed_costs = 10000.0 + (i // 3) * 1500.0  # hiring employees every few months
        
        finance = MonthlyFinance(
            month=month_str,
            marketing_spend=marketing_spend,
            fixed_costs=fixed_costs
        )
        db.add(finance)

    db.commit()

    # 2. Populate Customers
    # We will simulate a customer base that grows over time.
    # New customers are acquired each month. A percentage of customers cancel each month.
    customer_counter = 1
    active_customers = []

    for month_idx, month_str in enumerate(months):
        year, month_num = map(int, month_str.split("-"))
        
        # Determine marketing spend for this month
        finance = db.query(MonthlyFinance).filter_by(month=month_str).first()
        mkt_spend = finance.marketing_spend
        
        # New customers acquired: proportional to marketing spend with some randomness
        # organic search adds a baseline, ads add more
        acquired_count = int(mkt_spend / 100) + random.randint(15, 30)
        
        # Add new customers
        for _ in range(acquired_count):
            plan_name = random.choices(
                list(plans.keys()), 
                weights=[p["weight"] for p in plans.values()]
            )[0]
            price = plans[plan_name]["price"]
            
            channel = random.choices(channels, weights=channel_weights)[0]
            
            # Random signup day in the month
            day = random.randint(1, 28)
            signup_date = f"{month_str}-{day:02d}"
            
            customer = Customer(
                email=f"customer_{customer_counter}@example.com",
                plan_name=plan_name,
                monthly_price=price,
                signup_date=signup_date,
                status="active",
                cancel_date=None,
                acquisition_channel=channel
            )
            db.add(customer)
            db.flush()  # to get the ID
            
            active_customers.append({
                "id": customer.id,
                "signup_date": datetime.strptime(signup_date, "%Y-%m-%d"),
                "plan_name": plan_name,
                "price": price
            })
            customer_counter += 1
            
        # Simulate churn for already active customers
        # Monthly churn rate is around 4-6%
        churn_rate = 0.05 + random.uniform(-0.015, 0.015)
        num_to_churn = int(len(active_customers) * churn_rate)
        
        if num_to_churn > 0 and len(active_customers) > 0:
            customers_to_churn = random.sample(active_customers, min(num_to_churn, len(active_customers)))
            for c_info in customers_to_churn:
                # Can only churn after signup date
                # Choose a cancel date in the current month, after signup
                cancel_day = random.randint(15, 28)
                cancel_date_str = f"{month_str}-{cancel_day:02d}"
                
                # Fetch customer from DB and update status
                db_customer = db.query(Customer).filter_by(id=c_info["id"]).first()
                db_customer.status = "cancelled"
                db_customer.cancel_date = cancel_date_str
                
                # Remove from active list
                active_customers = [ac for ac in active_customers if ac["id"] != c_info["id"]]

    db.commit()
    print(f"Database successfully populated with {db.query(Customer).count()} total customers.")
    db.close()

if __name__ == "__main__":
    generate_mock_data()
