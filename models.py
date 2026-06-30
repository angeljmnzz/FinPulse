from sqlalchemy import Column, Integer, String, Float, Date
from database import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    plan_name = Column(String)  # Basic, Pro, Enterprise
    monthly_price = Column(Float)
    signup_date = Column(String)  # YYYY-MM-DD
    status = Column(String)  # active, cancelled
    cancel_date = Column(String, nullable=True)  # YYYY-MM-DD
    acquisition_channel = Column(String)  # Google Ads, Organic, LinkedIn, Referral

class MonthlyFinance(Base):
    __tablename__ = "monthly_finances"

    month = Column(String, primary_key=True, index=True)  # YYYY-MM
    marketing_spend = Column(Float)  # Used for CAC
    fixed_costs = Column(Float)  # Salaries, rent, software (used for Break-Even and Burn Rate)
