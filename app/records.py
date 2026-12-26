"""Fictional clinic data. Everything is built in memory at start-up."""
import base64
import os
import random
from datetime import date

FLAG = os.environ.get("FLAG", "NOVA{t0k3ns_4r3_ju5t_1ds_1n_d15gu153}")

# A chart number is the doctor's panel number plus one digit, given out in
# referral order. The directory shows panels; it never shows charts or tokens.
DOCTORS = {
    "405": ("Dr. Amara Oduya", "Family medicine", "Room 2", "ext. 205"),
    "412": ("Dr. Helen Marsh", "Internal medicine", "Room 4", "ext. 212"),
    "419": ("Dr. Tomas Rivera", "Cardiology", "Room 7", "ext. 219"),
    "426": ("Dr. Priya Nair", "Endocrinology", "Room 5", "ext. 226"),
    "438": ("Dr. Soren Lindqvist", "Rheumatology", "Room 9", "ext. 238"),
    "451": ("Dr. Grace Whitcombe", "Pediatrics", "Room 1", "ext. 251"),
}

# (test, unit, low, high, decimals); low=None means only an upper limit applies
PANELS = {
    "Complete blood count": [
        ("Hemoglobin", "g/dL", 12.0, 16.0, 1),
        ("White blood cells", "10³/µL", 4.0, 11.0, 1),
        ("Platelets", "10³/µL", 150, 400, 0),
        ("Hematocrit", "%", 36.0, 46.0, 1),
        ("Mean cell volume", "fL", 80, 100, 0),
    ],
    "Iron studies": [
        ("Ferritin", "ng/mL", 15, 150, 0),
        ("Serum iron", "µg/dL", 50, 170, 0),
        ("Total iron-binding capacity", "µg/dL", 250, 450, 0),
        ("Transferrin saturation", "%", 20, 50, 0),
    ],
    "Lipid panel": [
        ("Total cholesterol", "mg/dL", None, 200, 0),
        ("LDL cholesterol", "mg/dL", None, 130, 0),
        ("HDL cholesterol", "mg/dL", 40, 90, 0),
        ("Triglycerides", "mg/dL", None, 150, 0),
    ],
    "Inflammation markers": [
        ("C-reactive protein", "mg/L", None, 10.0, 1),
        ("Sedimentation rate", "mm/hr", None, 20, 0),
        ("Rheumatoid factor", "IU/mL", None, 14, 0),
        ("Uric acid", "mg/dL", 2.5, 7.0, 1),
    ],
}

PLAYER_CHART = "4127"

# chart: (patient, date of birth, referral date, [(panel, collected, note, values)])
# values=None fills in ordinary in-range results.
PATIENTS = {
    "4127": ("Maya Ellison", date(1991, 6, 3), date(2026, 11, 9), [
        ("Complete blood count", date(2026, 11, 11),
         "Hemoglobin is slightly low. Iron studies ordered to find out why.",
         [11.4, 6.2, 268, 34.8, 78]),
        ("Iron studies", date(2026, 11, 16),
         "Iron stores are low, which explains the blood count. Start daily iron and repeat the count in two weeks.",
         [9, 41, 462, 9]),
        ("Complete blood count", date(2026, 12, 1),
         "Hemoglobin is back in range. Keep taking iron until your follow-up visit.",
         [12.3, 6.0, 274, 37.1, 82]),
    ]),
    "4126": ("Owen Pritchard", date(1968, 2, 21), date(2026, 11, 5), [
        ("Lipid panel", date(2026, 11, 10), "All results in range. Repeat in one year.", None)]),
    "4128": ("Lena Sorokin", date(1984, 9, 12), date(2026, 11, 12), [
        ("Complete blood count", date(2026, 11, 17), "All results in range.", None)]),
    "4190": ("Walter Imes", date(1955, 1, 30), date(2026, 10, 22), [
        ("Lipid panel", date(2026, 10, 27), "All results in range on current medication.", None)]),
    "4261": ("Rosa Delgado", date(1979, 4, 8), date(2026, 11, 3), [
        ("Lipid panel", date(2026, 11, 6), "All results in range.", None)]),
    # Dr. Lindqvist's panel: neighbours of the target, told apart by referral date.
    "4380": ("Ivor Blackwood", date(1961, 7, 19), date(2026, 10, 6), [
        ("Inflammation markers", date(2026, 10, 9), "All results in range.", None)]),
    "4381": ("Celeste Amari", date(1973, 12, 2), date(2026, 10, 13), [
        ("Inflammation markers", date(2026, 10, 16), "Repeat in four weeks.", None),
        ("Inflammation markers", date(2026, 11, 13), "Steady. No further tests needed.", None)]),
    "4382": ("Hugh Tanaka", date(1958, 3, 27), date(2026, 10, 20), [
        ("Complete blood count", date(2026, 10, 23), "All results in range.", None)]),
    "4383": ("Nadia Farrow", date(1989, 8, 15), date(2026, 10, 29), [
        ("Inflammation markers", date(2026, 11, 2), "All results in range.", None)]),
    "4384": ("Peter Castellan", date(1966, 5, 6), date(2026, 11, 4), [
        ("Inflammation markers", date(2026, 11, 9), "Repeat in two weeks.", None),
        ("Inflammation markers", date(2026, 11, 23), "Steady. Review at next visit.", None)]),
    "4385": ("June Abernathy", date(1949, 10, 11), date(2026, 11, 11), [
        ("Complete blood count", date(2026, 11, 16), "All results in range.", None)]),
    "4386": ("Elias Thornbury", date(1977, 1, 24), date(2026, 11, 18), [
        ("Inflammation markers", date(2026, 11, 20),
         "Withdrawn. This tube carried the wrong label. See the second report on this chart.", None),
        ("Inflammation markers", date(2026, 11, 24),
         "Corrected result, replacing the first report on this chart. Release code: " + FLAG,
         [18.6, 34, 9, 5.8])]),
    "4387": ("Bridget Osei", date(1982, 11, 5), date(2026, 11, 25), [
        ("Inflammation markers", date(2026, 11, 30), "Repeat in one week.", None),
        ("Inflammation markers", date(2026, 12, 7), "All results in range.", None)]),
}


def make_token(chart, number):
    raw = f"{chart}{number}".encode()  # five characters, so base32 needs no padding
    return "rpt_" + base64.b32encode(raw).decode().lower()


def _rows(panel, values, rng):
    rows = []
    for i, (test, unit, low, high, places) in enumerate(PANELS[panel]):
        floor = low if low is not None else high * 0.3
        value = values[i] if values else rng.uniform(floor + (high - floor) * .15, high - (high - floor) * .15)
        if low is None:
            zone, pos, limits = (0, 75), 75 * value / high, f"up to {high:.{places}f}"
        else:
            zone = (25, 50)
            pos = 25 + 50 * (value - low) / (high - low)
            limits = f"{low:.{places}f} to {high:.{places}f}"
        status = "High" if value > high else "Low" if low is not None and value < low else "In range"
        rows.append(dict(test=test, unit=unit, value=f"{value:.{places}f}", limits=limits,
                         status=status, zone=zone, pos=round(min(97, max(3, pos)), 1)))
    return rows


def _build():
    reports = {}
    for chart, (name, born, referred, entries) in PATIENTS.items():
        for number, (panel, collected, note, values) in enumerate(entries, 1):
            token = make_token(chart, number)
            reports[token] = dict(
                token=token, chart=chart, number=number, patient=name, born=born,
                referred=referred, doctor=DOCTORS[chart[:3]][0], panel=panel,
                collected=collected, note=note,
                rows=_rows(panel, values, random.Random(token)))
    return reports


REPORTS = _build()
