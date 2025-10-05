from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class MaternityPeriod(BaseModel):
    start_age: int = Field(description="Wiek w latach na początku okresu macierzyńskiego")
    months: int = Field(description="Długość okresu w miesiącach")
    replacement_rate: float = Field(
        default=1.0, description="Procent podstawy zasiłku (1.0 = 100%, 0.7 = 70%)"
    )


class RetirementSimulationInput(BaseModel):
    desired_retirement_salary: float = Field(default=3000, description="Pożądana wysokość emerytury")
    salary_increase_percentage: float = Field(default=5, description="Procent wzrostu wynagrodzenia rocznie")
    current_salary: float = Field(default=10000, description="Obecne wynagrodzenie")
    age: int = Field(default=25, description="Obecny wiek")
    sex: Literal["M", "F"] = Field(default="M", description="Płeć")
    work_start_age: int = Field(default=25, description="Wiek rozpoczęcia pracy")
    work_end_age: int = Field(default=60, description="Wiek zakończenia pracy")
    planned_retirement_age: int = Field(default=65, description="Planowany wiek przejścia na emeryturę")
    current_contract_type: Literal["uop", "b2b", "uz"] = Field(default="uop", description="Obecny typ umowy")
    saving_rate: float = Field(default=20, description="Stopa oszczędności (procent)")
    inflation_rate: float = Field(default=3, description="Stopa inflacji (procent)")
    include_l4_calculation: bool = Field(default=True, description="Czy uwzględnić kalkulację L4")
    b2b_podstawa_opodatkowania: Optional[float] = Field(
        default=0, description="Podstawa opodatkowania dla B2B (minimum 60% przeciętnego wynagrodzenia)"
    )
    maternity_periods: List[MaternityPeriod] = Field(
        default=[], description="Lista okresów urlopu macierzyńskiego/rodzicielskiego"
    )
    b2b_has_voluntary_sickness: bool = Field(
        default=False, description="Czy B2B ma dobrowolne ubezpieczenie chorobowe (wpływa na zasiłek macierzyński)"
    )
