import random
from fastapi import APIRouter

from hackyeah_2025.logger import get_configured_logger

logger = get_configured_logger(__name__)

facts = [
    "Najwyższa wartość emerytury bez dodatków występuje w powiecie Gliwice i wynosi 48 673,53 zł (Rok 2024).",
    "Średnia przeciętnej emerytury wynosi 3713,32 zł dla wszystkich powiatów (Rok 2024).",
    "Najniższa wartość emerytury bez dodatków pielęgnacyjnych wynosi 0,02 zł i występuje w powiecie oleśnickim (Rok 2024).",
    "Najwyższa emerytura bez dodatków pielęgnacyjnych wynosi dla kobiet 37 874,5 zł (Rok 2024).",
    "Najwyższa emerytura bez dodatków pielęgnacyjnych wynosi dla mężczyzn 48 673,5 zł (Rok 2024).",
    "Średnia przeciętna emerytura bez dodatków pielęgnacyjnych po wszystkich powiatach wynosi 3045 zł dla kobiet i 4381 zł dla mężczyzn (Rok 2024).",
    "Średnia przeciętna emerytura z dodatkami pielęgnacyjnymi po wszystkich powiatach wynosi 3129 zł dla kobiet i 4488 zł dla mężczyzn (Rok 2024).",
    "Średnia emerytura bez dodatków w powiecie warszawskim wynosiła 4280 zł, a w powiecie krakowskim 4828 zł (Rok 2024).",
    "Średnia emerytura z dodatkami pielęgnacyjnymi w powiecie warszawskim wynosiła 4954 zł, a w powiecie krakowskim 4405 zł (Rok 2024).",
]

retirement_router = APIRouter(prefix="/intresting_fact", tags=["intresting_fact"])


@retirement_router.get("/fact")
def get_random_retirement_fact():
    """
    Zwraca losowy ciekawy fakt o emeryturach.
    """
    logger.info("Generating random retirement fact")
    fact = random.choice(facts)
    return {"fact": fact}
