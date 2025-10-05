from pydantic import BaseModel, Field
from typing import List


class DemographicDistributionFact(BaseModel):
    sex: List[str] = Field(..., description="Gender distribution in Poland")
    year: List[int] = Field(..., description="Year of the population data")
    population: List[int] = Field(..., description="Population count for given year")


class LabourRatioFact(BaseModel):
    year: int = Field(..., description="Year for the labour to seniors ratio")
    labour_people: int = Field(..., description="Number of people in the labour force")
    seniors: int = Field(..., description="Number of senior citizens")
    ratio: float = Field(..., description="Ratio of seniors to labour force")
