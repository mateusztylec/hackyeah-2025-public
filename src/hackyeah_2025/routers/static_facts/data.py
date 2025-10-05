"""
Polish demographics data as pandas DataFrame.
Contains population data by sex and year from 2022 to 2060.
"""

import pandas as pd

# Create pandas DataFrame directly from data
POLISH_DEMOGRAPHICS_DF = pd.DataFrame({
    'Sex': [
        'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females',
        'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females',
        'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females',
        'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females',
        'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females',
        'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females',
        'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females',
        'Males', 'Females', 'Males', 'Females', 'Males', 'Females', 'Males', 'Females'
    ],
    'Year': [
        2022, 2022, 2023, 2023, 2024, 2024, 2025, 2025, 2026, 2026,
        2027, 2027, 2028, 2028, 2029, 2029, 2030, 2030, 2031, 2031,
        2032, 2032, 2033, 2033, 2034, 2034, 2035, 2035, 2036, 2036,
        2037, 2037, 2038, 2038, 2039, 2039, 2040, 2040, 2041, 2041,
        2042, 2042, 2043, 2043, 2044, 2044, 2045, 2045, 2046, 2046,
        2047, 2047, 2048, 2048, 2049, 2049, 2050, 2050, 2051, 2051,
        2052, 2052, 2053, 2053, 2054, 2054, 2055, 2055, 2056, 2056,
        2057, 2057, 2058, 2058, 2059, 2059, 2060, 2060
    ],
    'Population': [
        18249321, 19517006, 18189987, 19460786, 18128696, 19403348, 18066229, 19345960, 18001290, 19287504,
        17965694, 19289077, 17941225, 19311768, 17888642, 19283589, 17821719, 19227832, 17746677, 19160226,
        17665549, 19084498, 17579453, 19001761, 17491298, 18914435, 17400347, 18823597, 17307024, 18729832,
        17213974, 18633481, 17119442, 18534617, 17023719, 18433886, 16927450, 18331412, 16830680, 18227508,
        16733569, 18122391, 16638295, 18016236, 16542489, 17909309, 16446079, 17799216, 16349190, 17688597,
        16251661, 17577701, 16153165, 17466461, 16055587, 17354917, 15956629, 17243033, 15856126, 17130732,
        15753842, 17015311, 15649644, 16899502, 15543411, 16783126, 15435298, 16665659, 15325205, 16547335,
        15213293, 16428047, 15099658, 16305064, 14984575, 16180790, 14870036, 16055570
    ]
})
