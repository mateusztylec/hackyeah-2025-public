import os
from fastapi import APIRouter
import pandas as pd
from collections import namedtuple
from hackyeah_2025.routers.static_facts.models import LabourRatioFact, DemographicDistributionFact
from hackyeah_2025.routers.static_facts.data import POLISH_DEMOGRAPHICS_DF

from hackyeah_2025.logger import get_configured_logger

logger = get_configured_logger(__name__)

static_facts_router = APIRouter(prefix="/static_facts", tags=["static_facts"])


@static_facts_router.get("/distribution", response_model=DemographicDistributionFact)
async def get_distribution() -> DemographicDistributionFact:
    """
    Get demografic facts about Poland
    """

 
    df = POLISH_DEMOGRAPHICS_DF

    sexes = df['Sex'].tolist()
    years = df['Year'].tolist()
    populations = df['Population'].tolist()

    logger.info(f"{sexes=}, {years=}, {populations=}")

    # Return the results
    return DemographicDistributionFact(
        sex=sexes,
        year=years,
        population=populations,
    )


@static_facts_router.get("/production_ratio", response_model=LabourRatioFact)
async def get_production_ratio(year: int) -> LabourRatioFact:
    """
    Get demografic facts about Poland
    """
    if year < 2015 or year > 2060:
        raise ValueError("Year must be between 2015 and 2060")

    year = (year // 10) * 10

    _dist = namedtuple("distribution", ["labour", "seniors"])
    data = {
        2015: _dist(24_000_000, 7_500_000),
        2020: _dist(22_800_000, 8_600_000),
        2030: _dist(21_600_000, 9_600_000),
        2040: _dist(20_000_000, 10_600_000),
        2050: _dist(17_400_000, 11_800_000),
        2060: _dist(16_000_000, 11_900_000),
    }
    seniors = data.get(year, _dist(0, 0)).seniors
    labour = data.get(year, _dist(0, 0)).labour

    logger.info(f"{year=}, {labour=}, {seniors=}")

    return LabourRatioFact(
        year=year,
        labour_people=labour,
        seniors=seniors,
        ratio=seniors / labour if labour != 0 else 0.0,
    )
