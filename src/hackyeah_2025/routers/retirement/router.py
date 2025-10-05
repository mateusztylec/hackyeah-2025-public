from fastapi import APIRouter

from hackyeah_2025.logger import get_configured_logger

from hackyeah_2025.routers.retirement.models import RetirementSimulationInput
from hackyeah_2025.routers.retirement.utils import calculate_retirement_statistic_new

logger = get_configured_logger(__name__)

retirement_router = APIRouter(prefix="/retirement", tags=["retirement"])


@retirement_router.post("/simulate")
def simulate_retirement(data: RetirementSimulationInput):
    logger.info("Starting retirement simulation")

    df = calculate_retirement_statistic_new(data=data)

    return df.to_dict(orient="list")
