# Retirement Simulation Endpoint Documentation

## Endpoint
`POST /retirement/simulate`

## Purpose
Simulates retirement pension calculations from work start age until age 100, accounting for different contract types (UOP, UZ, B2B), sick leave, maternity periods, and personal investments.

## Key Input Parameters

- **Demographics**: age, sex, work_start_age, work_end_age
- **Employment**: current_salary, current_contract_type (uop/uz/b2b), salary_increase_percentage
- **B2B specific**: b2b_podstawa_opodatkowania (tax base, min 60% avg salary), b2b_has_voluntary_sickness
- **Economics**: inflation_rate, saving_rate (% of salary invested)
- **Optional**: include_l4_calculation (sick leave), maternity_periods (list of periods with start_age, months, replacement_rate)

## Core Logic

### Contribution Calculation (19.52% of salary)
- **UOP/UZ**: Monthly contributions from gross salary, capped at 30x average salary
- **B2B**: Based on declared tax base (min 60% avg salary), capped at 30x average salary
- All contributions are annually valorized using historical ZUS indexation rate (~7.94%)

### Sick Leave Impact
- Age-based sick leave days reduce effective working time (and contributions) for UOP/UZ
- B2B unaffected by sick leave unless voluntary sickness insurance opted

### Maternity Leave Handling
- Each maternity period specifies: start_age, duration (months), replacement_rate (e.g., 100% or 70%)
- Contributions calculated based on maternity benefit (replacement_rate × salary base)
- For B2B: only applies if b2b_has_voluntary_sickness is true

### Pension Calculation
- Formula: `accumulated_contributions / months_left_until_death / 12`
- Life expectancy: M=78, F=82 years
- Calculated for each contract type separately (UOP, UZ, B2B) regardless of current type

### Investment Account
- Monthly savings = gross_salary × saving_rate (during working years only)
- Grows at investment_growth_rate = inflation × 1.01 (1% above inflation)
- At retirement: distributed equally across remaining life months
- Added to DEFAULT pension only (based on current_contract_type)

## Output Format (JSON)

Dictionary with column arrays (orient="list"):

```json
{
  "year": [2025, 2026, ...],
  "age": [25, 26, ...],
  "is_working": [true, true, ...],
  "gross_salary": [10000, 10500, ...],
  "sick_leave_days": [5, 4, ...],

  "aggregated_contributions_uop": [...],
  "aggregated_contributions_uop_with_sick_leave": [...],
  "pension_uop": [...],
  "pension_uop_with_sick_leave": [...],

  "aggregated_contributions_uz": [...],
  "aggregated_contributions_uz_with_sick_leave": [...],
  "pension_uz": [...],
  "pension_uz_with_sick_leave": [...],

  "aggregated_contributions_b2b": [...],
  "aggregated_contributions_b2b_with_sick_leave": [...],
  "pension_b2b": [...],
  "pension_b2b_with_sick_leave": [...],

  "aggregated_contributions_default": [...],
  "aggregated_contributions_default_with_sick_leave": [...],
  "pension_default": [...],
  "pension_default_with_sick_leave": [...],

  "accumulated_investments": [...],
  "pension_with_investments": [...],
  "pension_with_sick_leave_and_investments": [...],

  "months_left": [636, 624, ...]
}
```

Each array has entries from work_start_age to age 100.

## Key Constants
- UOP/UZ contribution rate: 19.52%
- B2B contribution rate: 19.52%
- Average monthly salary: 8673 PLN
- Pension valorization rate: ~7.94% annually (historical ZUS average)