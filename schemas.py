from pydantic import BaseModel, Field
from typing import List, Optional

class SimulationInput(BaseModel):
    initial_investment: float = Field(..., description="Inversión inicial para el proyecto (ej. campaña de marketing)")
    monthly_marketing_spend: float = Field(..., description="Gasto mensual de marketing proyectado")
    fixed_costs: float = Field(..., description="Gastos fijos de la empresa (salarios, servidores, etc.)")
    arpu: float = Field(..., description="Ingreso medio mensual por cliente (Average Revenue Per User)")
    expected_growth_rate: float = Field(..., description="Tasa de crecimiento mensual esperada de clientes (ej. 0.05 para 5%)")
    churn_rate: float = Field(..., description="Tasa de cancelación mensual esperada (ej. 0.04 para 4%)")
    discount_rate: float = Field(..., description="Tasa de descuento anual (ej. 0.10 para 10%)")

class SimulationMonthResult(BaseModel):
    month: int
    new_customers: int
    churned_customers: int
    active_customers: int
    mrr: float
    costs: float
    net_cash_flow: float
    cumulative_cash: float

class SimulationResult(BaseModel):
    monthly_forecast: List[SimulationMonthResult]
    npv: float = Field(..., description="Valor Actual Neto (VAN)")
    irr: Optional[float] = Field(None, description="Tasa Interna de Retorno (TIR) anualizada")
    break_even_customers: int = Field(..., description="Número de clientes para alcanzar el punto de equilibrio")
    payback_period: Optional[int] = Field(None, description="Periodo de recuperación de la inversión (meses)")
    is_profitable: bool = Field(..., description="¿Es el proyecto rentable a 12 meses (VAN > 0)?")
