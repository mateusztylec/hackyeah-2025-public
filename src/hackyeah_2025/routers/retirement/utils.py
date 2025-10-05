import os

import pandas as pd

from hackyeah_2025.logger import get_configured_logger
from hackyeah_2025.routers.retirement.data import (
    B2B_TAX_RATE,
    PENSION_CONTRIBUTION_INDEXATION_RATE,
    UOP_UZ_TAX_RATE,
    AVERAGE_MAN_LIFE_EXPECTANCY,
    AVERAGE_WOMAN_LIFE_EXPECTANCY,
    AVERAGE_MONTH_SALARY,
    MINIMUM_WAGE_2025,
    MALY_ZUS_PLUS_INCOME_LIMIT,
    MALY_ZUS_PLUS_MIN_BASE,
    DUZY_ZUS_MIN_BASE,
    ECONOMIC_PROJECTIONS
)
from hackyeah_2025.routers.retirement.models import RetirementSimulationInput
from hackyeah_2025.routers.retirement.data import SICK_LEAVE_DATA

logger = get_configured_logger(__name__)


def calculate_retirement_statistic(data: RetirementSimulationInput):

    # Grabing data
    CURRENT_YEAR = 2025
    inflate_rate = 1 + (data.inflation_rate / 100)
    salary_increase_rate = 1 + (data.salary_increase_percentage / 100)
    current_age = data.age
    gender = data.sex
    gross_salary = data.current_salary
    b2b_podstawa_opodatkowania = data.b2b_podstawa_opodatkowania
    work_start_age = data.work_start_age
    work_end_age = data.work_end_age
    years = work_end_age - work_start_age
    years_lst = []
    simulated_pension = []
    simulated_pension_with_sick_leave = []
    gross_salary_lst = []
    aggregated_contributions_lst = []
    aggregated_contributions_with_sick_leave_lst = []
    aggregated_contributions = 0
    aggregated_contributions_with_sick_leave = 0
    current_average_salary = AVERAGE_MONTH_SALARY
    sex_life_expectancy_mapper = {"M": AVERAGE_MAN_LIFE_EXPECTANCY, "F": AVERAGE_WOMAN_LIFE_EXPECTANCY}
    logger.info(data)
    _abs_path = os.path.abspath(os.path.dirname(__file__))

    sick_leave_df = SICK_LEAVE_DATA

    for i in range(years):
        # calculating current age
        age = work_start_age + i
        # calculating sick leave days if needed
        sick_leave_days = 0
        if data.include_l4_calculation:
            if age < 18:
                sick_leave_days = 15
            elif age > 65:
                if gender == "M":
                    sick_leave_days = 60
                else:
                    sick_leave_days = 40
            else:
                sick_leave_days = int(
                    sick_leave_df[(sick_leave_df["age"] == age) & (sick_leave_df["sex"] == gender)]["avg"].values[0]
                )

        # Adding yearly contributions (19.52% of gross salary)
        if data.current_contract_type in ["uop", "uz"]:
            # Including information that contributions cannot be higher than 30 times average salary
            # Without sick leave
            aggregated_contributions += min(current_average_salary * 30, gross_salary * 12 * UOP_UZ_TAX_RATE)
            # With sick leave
            aggregated_contributions_with_sick_leave += min(
                current_average_salary * 30, gross_salary * 12 * UOP_UZ_TAX_RATE * (365 - sick_leave_days) / 365
            )
        else:
            # Without sick leave
            aggregated_contributions += min(
                current_average_salary * 30, b2b_podstawa_opodatkowania * 12 * B2B_TAX_RATE
            )  # assuming minimum B2B contribution
            # With sick leave (B2B doesn't have sick leave impact on contributions, so same value)
            aggregated_contributions_with_sick_leave += min(
                current_average_salary * 30, b2b_podstawa_opodatkowania * 12 * B2B_TAX_RATE
            )
            b2b_podstawa_opodatkowania *= salary_increase_rate

        # taking life expectancy
        life_expectancy = sex_life_expectancy_mapper[gender]

        # Calculating months life left
        months_left = (life_expectancy - age) * 12

        # Calculated pension based on aggregated contributions and months left
        calculated_pension = (aggregated_contributions / months_left) / 12
        calculated_pension_with_sick_leave = (aggregated_contributions_with_sick_leave / months_left) / 12

        # Storing results
        years_lst.append(age)
        simulated_pension.append(round(calculated_pension, 2))
        simulated_pension_with_sick_leave.append(round(calculated_pension_with_sick_leave, 2))
        gross_salary_lst.append(round(gross_salary, 2))
        aggregated_contributions_lst.append(round(aggregated_contributions, 2))
        aggregated_contributions_with_sick_leave_lst.append(round(aggregated_contributions_with_sick_leave, 2))
        logger.info(
            f"Age: {age}, Contributions: {aggregated_contributions}, "
            f"Contributions with sick leave: {aggregated_contributions_with_sick_leave}, "
            f"Simulated Pension: {calculated_pension}, Pension with sick leave: {calculated_pension_with_sick_leave}, "
            f"Months Left: {months_left}"
        )

        # Zwiekszenie wynagrodzenia i waloryzacja skladek
        # Adding interest to previous years contributions
        aggregated_contributions *= PENSION_CONTRIBUTION_INDEXATION_RATE
        aggregated_contributions_with_sick_leave *= PENSION_CONTRIBUTION_INDEXATION_RATE
        # Increasing gross salary
        gross_salary *= salary_increase_rate
        # Increasing average salary
        current_average_salary *= inflate_rate

    pension_after_inflation = simulated_pension[-1] / (inflate_rate ** len(years_lst))
    pension_after_inflation_with_sick_leave = simulated_pension_with_sick_leave[-1] / (inflate_rate ** len(years_lst))
    return (
        gross_salary_lst,
        aggregated_contributions_lst,
        simulated_pension,
        aggregated_contributions_with_sick_leave_lst,
        simulated_pension_with_sick_leave,
        years_lst,
        pension_after_inflation,
        pension_after_inflation_with_sick_leave,
    )


def calculate_retirement_statistic_new(data: RetirementSimulationInput) -> pd.DataFrame:
    """
    Same calculation as calculate_retirement_statistic but returns a single DataFrame
    with years as rows and all metrics as columns.
    Extended to calculate until age 100, but salary stops after work_end_year.
    """
    # Grabing data
    CURRENT_YEAR = 2025
    MAX_AGE = 100
    inflate_rate = 1 + (data.inflation_rate / 100)
    salary_increase_rate = 1 + (data.salary_increase_percentage / 100)
    current_age = data.age
    gender = data.sex
    gross_salary = data.current_salary
    work_start_age = data.work_start_age
    work_end_age = data.work_end_age

    # Calculate total years from work start until age 100
    years_until_100 = MAX_AGE - work_start_age
    # Calculate current year offset (years from work_start_age to current_age)
    year_offset = current_age - work_start_age

    # Separate contributions for each contract type
    aggregated_contributions_uop = 0
    aggregated_contributions_uop_with_sick_leave = 0
    aggregated_contributions_uz = 0
    aggregated_contributions_uz_with_sick_leave = 0
    aggregated_contributions_b2b = 0
    aggregated_contributions_b2b_with_sick_leave = 0

    current_average_salary = AVERAGE_MONTH_SALARY
    sex_life_expectancy_mapper = {"M": AVERAGE_MAN_LIFE_EXPECTANCY, "F": AVERAGE_WOMAN_LIFE_EXPECTANCY}

    # Investment calculations
    investment_growth_rate = inflate_rate * 1.01  # 1% above inflation
    saving_rate_decimal = data.saving_rate / 100
    accumulated_investments = 0

    # B2B salary tracking (separate from UOP/UZ)
    # If b2b_podstawa_opodatkowania is 0 or not set, we'll use the minimum base later
    b2b_podstawa_opodatkowania_tracker = data.b2b_podstawa_opodatkowania if data.b2b_podstawa_opodatkowania else 0

    # Track annual income for Mały ZUS Plus eligibility (based on actual salary, not declared base)
    current_minimum_wage = MINIMUM_WAGE_2025
    b2b_annual_salary = gross_salary * 12  # Annual salary for Mały ZUS Plus check

    logger.info(data)
    _abs_path = os.path.abspath(os.path.dirname(__file__))

    sick_leave_df = SICK_LEAVE_DATA

    # Build maternity calendar: map year -> {months: int, avg_rate: float}
    maternity_map = {}

    def add_maternity_to_year(year: int, rate: float):
        if year not in maternity_map:
            maternity_map[year] = {"months": 0, "sum_rates": 0.0}
        maternity_map[year]["months"] += 1
        maternity_map[year]["sum_rates"] += rate

    for mp in data.maternity_periods:
        start_year = CURRENT_YEAR + (mp.start_age - data.work_start_age)
        current_year_iter = start_year
        current_month = 0

        for _ in range(mp.months):
            add_maternity_to_year(current_year_iter, mp.replacement_rate)
            current_month += 1
            if current_month >= 12:
                current_year_iter += 1
                current_month = 0

    # Calculate average rates per year
    for year_key, values in maternity_map.items():
        values["avg_rate"] = values["sum_rates"] / max(1, values["months"])

    # List to hold row data
    rows = []

    # Track last valid pension values for when months_left <= 0
    last_valid_pension_uop = 0
    last_valid_pension_uop_with_sick_leave = 0
    last_valid_pension_uz = 0
    last_valid_pension_uz_with_sick_leave = 0
    last_valid_pension_b2b = 0
    last_valid_pension_b2b_with_sick_leave = 0
    last_valid_pension_default = 0
    last_valid_pension_default_with_sick_leave = 0
    last_valid_pension_with_investments = 0
    last_valid_pension_with_sick_leave_and_investments = 0

    # Track actual predicted pension state
    actual_pension_started = False
    actual_pension_base_amount = 0.0  # ZUS pension component (fixed at retirement age)
    remaining_investment_capital = 0.0  # Investment account balance
    
    for i in range(years_until_100):
        # calculating current age
        age = work_start_age + i
        # calculating current year
        year = CURRENT_YEAR + (i - year_offset)
        # salary_increase_rate = ECONOMIC_PROJECTIONS[ECONOMIC_PROJECTIONS['rok'] == year]['realny_wzrost_wynagrodzenia'].values[0]

        # Check if still working (before work end age)
        is_working = age < work_end_age

        # Check for maternity period in current year
        months_maternity = maternity_map.get(year, {}).get("months", 0)
        avg_rate_maternity = maternity_map.get(year, {}).get("avg_rate", 0.0)
        has_maternity = months_maternity > 0

        # calculating sick leave days if needed (only while working and not on maternity)
        sick_leave_days = 0
        if is_working and data.include_l4_calculation and not has_maternity:
            if age < 18:
                sick_leave_days = 15
            elif age > 65:
                if gender == "M":
                    sick_leave_days = 60
                else:
                    sick_leave_days = 40
            else:
                sick_leave_days = int(
                    sick_leave_df[(sick_leave_df["age"] == age) & (sick_leave_df["sex"] == gender)]["avg"].values[0]
                )

        # Adding yearly contributions for ALL contract types (calculate all scenarios)
        if is_working:
            # Calculate working months (excluding maternity)
            months_working = 12 - months_maternity

            # --- UOP/UZ contributions ---
            # Maternity base (approximation: current gross salary as proxy for 12-month average)
            maternity_base_uop_month = gross_salary * avg_rate_maternity if has_maternity else 0.0

            # Contributions from maternity months (no sick leave deduction)
            uop_maternity_annual = months_maternity * maternity_base_uop_month * UOP_UZ_TAX_RATE

            # Contributions from working months (with sick leave deduction)
            uop_work_annual = months_working * gross_salary * UOP_UZ_TAX_RATE
            uop_work_annual_with_sick = (
                months_working * gross_salary * UOP_UZ_TAX_RATE * (365 - sick_leave_days) / 365
                if sick_leave_days > 0
                else uop_work_annual
            )

            # Total UOP contributions (capped at 30x average salary)
            uop_total_annual = min(current_average_salary * 30, uop_maternity_annual + uop_work_annual)
            uop_total_annual_with_sick = min(
                current_average_salary * 30, uop_maternity_annual + uop_work_annual_with_sick
            )

            aggregated_contributions_uop += uop_total_annual
            aggregated_contributions_uop_with_sick_leave += uop_total_annual_with_sick

            # UZ identical to UOP
            aggregated_contributions_uz += uop_total_annual
            aggregated_contributions_uz_with_sick_leave += uop_total_annual_with_sick

            # --- B2B contributions ---
            # Determine if qualifies for Mały ZUS Plus (based on annual SALARY, not declared base)
            qualifies_for_maly_zus = b2b_annual_salary <= MALY_ZUS_PLUS_INCOME_LIMIT

            if qualifies_for_maly_zus:
                # Mały ZUS Plus: 30% of minimum wage (najtańsza opcja)
                min_base_b2b_month = 0.30 * current_minimum_wage
            else:
                # Duży ZUS: 60% of average salary
                min_base_b2b_month = 0.60 * current_average_salary

            # If declared base is 0 or not set, use the minimum required base
            if b2b_podstawa_opodatkowania_tracker > 0:
                b2b_base_work_month = max(b2b_podstawa_opodatkowania_tracker, min_base_b2b_month)
            else:
                b2b_base_work_month = min_base_b2b_month

            # Maternity contributions (only if voluntary sickness insurance)
            if data.b2b_has_voluntary_sickness and has_maternity:
                b2b_maternity_base_month = min_base_b2b_month * avg_rate_maternity
                b2b_maternity_annual = months_maternity * b2b_maternity_base_month * B2B_TAX_RATE
            else:
                b2b_maternity_annual = 0.0

            # Working months contributions
            b2b_work_annual = months_working * b2b_base_work_month * B2B_TAX_RATE

            # Total B2B contributions (capped)
            b2b_total_annual = min(current_average_salary * 30, b2b_maternity_annual + b2b_work_annual)

            aggregated_contributions_b2b += b2b_total_annual
            aggregated_contributions_b2b_with_sick_leave += b2b_total_annual  # B2B no sick leave impact

            # Update B2B salary tracker (only if it was initially set)
            if b2b_podstawa_opodatkowania_tracker > 0:
                b2b_podstawa_opodatkowania_tracker *= salary_increase_rate

            # Update annual salary for next year's Mały ZUS Plus check
            b2b_annual_salary = gross_salary * 12

            # Add to investment account (only from working months, not maternity)
            monthly_savings_from_salary = gross_salary * saving_rate_decimal
            accumulated_investments += months_working * monthly_savings_from_salary

        # taking life expectancy
        life_expectancy = sex_life_expectancy_mapper[gender]

        # Calculating months life left
        months_left = (life_expectancy - age) * 12

        # Calculated pension based on aggregated contributions and months left
        if months_left > 0:
            # Calculate pensions for each contract type
            pension_uop = (aggregated_contributions_uop / months_left) / 12
            pension_uop_with_sick_leave = (aggregated_contributions_uop_with_sick_leave / months_left) / 12

            pension_uz = (aggregated_contributions_uz / months_left) / 12
            pension_uz_with_sick_leave = (aggregated_contributions_uz_with_sick_leave / months_left) / 12

            pension_b2b = (aggregated_contributions_b2b / months_left) / 12
            pension_b2b_with_sick_leave = (aggregated_contributions_b2b_with_sick_leave / months_left) / 12

            # Determine default pension based on current contract type
            if data.current_contract_type == "uop":
                pension_default = pension_uop
                pension_default_with_sick_leave = pension_uop_with_sick_leave
            elif data.current_contract_type == "uz":
                pension_default = pension_uz
                pension_default_with_sick_leave = pension_uz_with_sick_leave
            else:  # b2b
                pension_default = pension_b2b
                pension_default_with_sick_leave = pension_b2b_with_sick_leave

            # Calculate monthly investment payout (divide accumulated investments by months left)
            monthly_investment_payout = accumulated_investments / months_left

            # Add investment payout to DEFAULT pensions only
            pension_with_investments = pension_default + monthly_investment_payout
            pension_with_sick_leave_and_investments = pension_default_with_sick_leave + monthly_investment_payout

            # Store these as last valid values
            last_valid_pension_uop = pension_uop
            last_valid_pension_uop_with_sick_leave = pension_uop_with_sick_leave
            last_valid_pension_uz = pension_uz
            last_valid_pension_uz_with_sick_leave = pension_uz_with_sick_leave
            last_valid_pension_b2b = pension_b2b
            last_valid_pension_b2b_with_sick_leave = pension_b2b_with_sick_leave
            last_valid_pension_default = pension_default
            last_valid_pension_default_with_sick_leave = pension_default_with_sick_leave
            last_valid_pension_with_investments = pension_with_investments
            last_valid_pension_with_sick_leave_and_investments = pension_with_sick_leave_and_investments
        else:
            # Keep last valid pension values instead of zeros
            pension_uop = last_valid_pension_uop
            pension_uop_with_sick_leave = last_valid_pension_uop_with_sick_leave
            pension_uz = last_valid_pension_uz
            pension_uz_with_sick_leave = last_valid_pension_uz_with_sick_leave
            pension_b2b = last_valid_pension_b2b
            pension_b2b_with_sick_leave = last_valid_pension_b2b_with_sick_leave
            pension_default = last_valid_pension_default
            pension_default_with_sick_leave = last_valid_pension_default_with_sick_leave
            pension_with_investments = last_valid_pension_with_investments
            pension_with_sick_leave_and_investments = last_valid_pension_with_sick_leave_and_investments

        # Calculate inflation adjustment for current row (relative to first year)
        years_from_start = i
        calculation_start_year = year - years_from_start
        years_lst = [i for i in range(calculation_start_year, calculation_start_year + years_from_start + 1)]
        inflation_rates = ECONOMIC_PROJECTIONS[ECONOMIC_PROJECTIONS['rok'].isin(years_lst)]['inflacja'].values
        inflation_adjustment_factor = 1.0
        for rate in inflation_rates:
            inflation_adjustment_factor *= rate

        # Calculate actual predicted pension based on planned retirement age
        # This represents the pension that will actually be received starting from planned_retirement_age
        if age < data.planned_retirement_age:
            # Before planned retirement age, no pension is received
            actual_predicted_pension = 0.0
        else:
            # At or after planned retirement age, calculate pension based on:
            # 1. Accumulated capital at planned_retirement_age
            # 2. Life expectancy at planned_retirement_age (used as divisor)
            # 3. Additional contributions if working past planned_retirement_age
            # 4. Investment account is depleted as pension is paid out

            months_left_at_retirement = (life_expectancy - data.planned_retirement_age) * 12

            if not actual_pension_started:
                # First year of retirement - initialize pension components
                actual_pension_started = True

                # Calculate ZUS pension component (fixed at retirement age)
                if months_left_at_retirement > 0:
                    actual_pension_base_amount = (
                        (
                            aggregated_contributions_uop
                            if data.current_contract_type == "uop"
                            else (
                                aggregated_contributions_uz
                                if data.current_contract_type == "uz"
                                else aggregated_contributions_b2b
                            )
                        )
                        / months_left_at_retirement
                    ) / 12
                    # Transfer investment account to separate pension tracking
                    remaining_investment_capital = accumulated_investments
                else:
                    actual_pension_base_amount = 0.0
                    remaining_investment_capital = 0.0

                # Calculate total pension for first year
                if months_left_at_retirement > 0 and remaining_investment_capital > 0:
                    monthly_investment_withdrawal = remaining_investment_capital / months_left_at_retirement
                    actual_predicted_pension = actual_pension_base_amount + monthly_investment_withdrawal
                else:
                    actual_predicted_pension = actual_pension_base_amount
            else:
                # Subsequent years after retirement
                # Apply valorization to ZUS pension component (grows each year)
                actual_pension_base_amount *= PENSION_CONTRIBUTION_INDEXATION_RATE

                # If still working, recalculate ZUS component with new contributions
                if is_working and months_left > 0:
                    # Recalculate ZUS pension with new contributions (which already includes valorization)
                    actual_pension_base_amount = pension_default

                # Calculate monthly investment withdrawal based on remaining capital
                if remaining_investment_capital > 0 and months_left > 0:
                    # Withdraw from investment account for this year (12 months)
                    monthly_investment_withdrawal = remaining_investment_capital / months_left
                    annual_withdrawal = monthly_investment_withdrawal * 12

                    # Deduct annual withdrawal from investment capital
                    remaining_investment_capital = max(0, remaining_investment_capital - annual_withdrawal)

                    # Grow remaining investment capital
                    remaining_investment_capital *= investment_growth_rate

                    # Calculate new monthly withdrawal for display
                    if months_left > 12:
                        monthly_investment_payout_actual = remaining_investment_capital / (months_left - 12)
                    else:
                        monthly_investment_payout_actual = 0.0

                    actual_predicted_pension = actual_pension_base_amount + monthly_investment_payout_actual
                else:
                    # Investment account depleted, only ZUS pension remains
                    actual_predicted_pension = actual_pension_base_amount

        # Store row data
        rows.append(
            {
                "year": year,
                "age": age,
                "is_working": is_working,
                "gross_salary": round(gross_salary, 2) if is_working else 0,
                "sick_leave_days": sick_leave_days,
                # UOP columns
                "aggregated_contributions_uop": round(aggregated_contributions_uop, 2),
                "aggregated_contributions_uop_with_sick_leave": round(aggregated_contributions_uop_with_sick_leave, 2),
                "pension_uop": round(pension_uop, 2),
                "pension_uop_with_sick_leave": round(pension_uop_with_sick_leave, 2),
                # UZ columns
                "aggregated_contributions_uz": round(aggregated_contributions_uz, 2),
                "aggregated_contributions_uz_with_sick_leave": round(aggregated_contributions_uz_with_sick_leave, 2),
                "pension_uz": round(pension_uz, 2),
                "pension_uz_with_sick_leave": round(pension_uz_with_sick_leave, 2),
                # B2B columns
                "aggregated_contributions_b2b": round(aggregated_contributions_b2b, 2),
                "aggregated_contributions_b2b_with_sick_leave": round(aggregated_contributions_b2b_with_sick_leave, 2),
                "pension_b2b": round(pension_b2b, 2),
                "pension_b2b_with_sick_leave": round(pension_b2b_with_sick_leave, 2),
                # Default (selected contract type) columns
                "aggregated_contributions_default": round(
                    (
                        aggregated_contributions_uop
                        if data.current_contract_type == "uop"
                        else (
                            aggregated_contributions_uz
                            if data.current_contract_type == "uz"
                            else aggregated_contributions_b2b
                        )
                    ),
                    2,
                ),
                "aggregated_contributions_default_with_sick_leave": round(
                    (
                        aggregated_contributions_uop_with_sick_leave
                        if data.current_contract_type == "uop"
                        else (
                            aggregated_contributions_uz_with_sick_leave
                            if data.current_contract_type == "uz"
                            else aggregated_contributions_b2b_with_sick_leave
                        )
                    ),
                    2,
                ),
                "pension_default": round(pension_default, 2),
                "pension_default_with_sick_leave": round(pension_default_with_sick_leave, 2),
                # Inflation-adjusted pension columns (deflated to present value)
                "pension_default_after_inflation": round(actual_predicted_pension / inflation_adjustment_factor, 2),
                "pension_default_with_sick_leave_after_inflation": round(pension_default_with_sick_leave / inflation_adjustment_factor, 2),
                # Investment columns
                "months_left": months_left,
                "accumulated_investments": round(accumulated_investments, 2),
                "pension_with_investments": round(pension_with_investments, 2),
                "pension_with_sick_leave_and_investments": round(pension_with_sick_leave_and_investments, 2),
                # Actual predicted pension (zero before planned_retirement_age, calculated after)
                "actual_predicted_pension": round(actual_predicted_pension, 2),
            }
        )

        logger.info(
            f"Age: {age}, Working: {is_working}, "
            f"Contributions UOP: {aggregated_contributions_uop}, "
            f"UZ: {aggregated_contributions_uz}, "
            f"B2B: {aggregated_contributions_b2b}, "
            f"Default Pension: {pension_default}, "
            f"Pension with sick leave: {pension_default_with_sick_leave}, "
            f"Months Left: {months_left}"
        )

        # Zwiekszenie wynagrodzenia i waloryzacja sklade
        # Adding interest to previous years contributions (always indexed) for ALL contract types
        pension_indexation_rate = ECONOMIC_PROJECTIONS[ECONOMIC_PROJECTIONS['rok'] == year]['waloryzacja_skladek'].values[0]
        aggregated_contributions_uop *= pension_indexation_rate
        aggregated_contributions_uop_with_sick_leave *= pension_indexation_rate
        aggregated_contributions_uz *= pension_indexation_rate
        aggregated_contributions_uz_with_sick_leave *= pension_indexation_rate
        aggregated_contributions_b2b *= pension_indexation_rate
        aggregated_contributions_b2b_with_sick_leave *= pension_indexation_rate

        # Grow investments by investment growth rate (regardless of working status)
        accumulated_investments *= investment_growth_rate

        # Increasing gross salary only if still working
        if is_working:
            gross_salary *= salary_increase_rate


        current_inflate_rate = ECONOMIC_PROJECTIONS[ECONOMIC_PROJECTIONS['rok'] == year]['inflacja'].values[0]
        # Increasing average salary (inflation continues regardless)
        current_average_salary *= current_inflate_rate

        # Increasing minimum wage (inflation continues regardless)
        current_minimum_wage *= current_inflate_rate

    # Create DataFrame
    df = pd.DataFrame(rows)

    return df


if __name__ == "__main__":
    # %%
    from hackyeah_2025.routers.retirement.utils import (
        calculate_retirement_statistic_new,
        RetirementSimulationInput,
    )

    from hackyeah_2025.routers.retirement.models import MaternityPeriod

    # Test 1: Typical male (no maternity leave)
    test_data_male = RetirementSimulationInput(
        age=30,
        sex="M",
        current_salary=8000.0,
        current_contract_type="b2b",
        work_start_age=25,
        work_end_age=65,
        planned_retirement_age=65,
        inflation_rate=3.0,
        salary_increase_percentage=5.0,
        include_l4_calculation=True,
        b2b_podstawa_opodatkowania=0,
        maternity_periods=[],
        b2b_has_voluntary_sickness=False,
        saving_rate=0,
    )

    # Test 2: Typical female with 2 kids (2 maternity leaves)
    # First child at age 28 (12 months: 6 months at 100%, 6 months at 70%)
    # Second child at age 31 (12 months: 6 months at 100%, 6 months at 70%)
    test_data_female = RetirementSimulationInput(
        age=30,
        sex="F",
        current_salary=8000.0,
        current_contract_type="uop",
        work_start_age=25,
        work_end_age=60,
        planned_retirement_age=65,
        inflation_rate=3.0,
        salary_increase_percentage=5.0,
        include_l4_calculation=True,
        b2b_podstawa_opodatkowania=5203.0,
        maternity_periods=[
            MaternityPeriod(start_age=28, months=6, replacement_rate=1.0),  # First child: 100% for 6 months
            MaternityPeriod(start_age=28, months=6, replacement_rate=0.7),  # First child: 70% for 6 months
            MaternityPeriod(start_age=31, months=6, replacement_rate=1.0),  # Second child: 100% for 6 months
            MaternityPeriod(start_age=31, months=6, replacement_rate=0.7),  # Second child: 70% for 6 months
        ],
        b2b_has_voluntary_sickness=False,
    )

    df_results_male = calculate_retirement_statistic_new(test_data_male)
    df_results_female = calculate_retirement_statistic_new(test_data_female)

    print("Male pension comparison:")
    print(df_results_male[["year", "age", "pension_default"]].tail(10))
    print("\nFemale pension comparison (with 2 maternity leaves):")
    print(df_results_female[["year", "age", "pension_default"]].tail(10))
