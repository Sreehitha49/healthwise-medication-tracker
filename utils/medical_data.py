"""
utils/medical_data.py
Local lightweight datasets for medication interaction checks,
Indian dietary recommendations, and reference health ranges.

NOTE: This is a small educational/demo dataset, NOT a clinical database.
Always direct users to a pharmacist/doctor for real interaction checks.
"""

# A small demo interaction-pairs dataset (lowercase names).
# Each tuple: (drug_a, drug_b, severity, description)
INTERACTION_PAIRS = [
    ("warfarin", "aspirin", "high",
     "Increased risk of bleeding when combined. Requires close monitoring."),
    ("warfarin", "ibuprofen", "high",
     "NSAIDs can increase bleeding risk with warfarin."),
    ("metformin", "alcohol", "moderate",
     "Alcohol may increase risk of lactic acidosis with metformin."),
    ("simvastatin", "grapefruit", "moderate",
     "Grapefruit can increase statin levels, raising side-effect risk."),
    ("lisinopril", "ibuprofen", "moderate",
     "NSAIDs may reduce the blood-pressure-lowering effect and affect kidney function."),
    ("sertraline", "tramadol", "high",
     "Combination increases risk of serotonin syndrome."),
    ("levothyroxine", "calcium carbonate", "moderate",
     "Calcium can reduce absorption of levothyroxine; separate doses by 4 hours."),
    ("aspirin", "ibuprofen", "moderate",
     "Taking together may reduce aspirin's heart-protective effect and raise GI bleeding risk."),
    ("amlodipine", "simvastatin", "moderate",
     "Amlodipine can raise simvastatin levels; dose limits may apply."),
    ("digoxin", "furosemide", "moderate",
     "Diuretic-induced low potassium can increase digoxin toxicity risk."),
]


def check_interactions(medication_names):
    """
    Given a list of medication names (strings), return a list of
    potential interaction warnings found in the local demo dataset.
    """
    names = [m.strip().lower() for m in medication_names if m.strip()]
    warnings = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            for drug_a, drug_b, severity, desc in INTERACTION_PAIRS:
                pair = {a, b}
                if pair == {drug_a, drug_b}:
                    warnings.append({
                        "drug_a": names[i],
                        "drug_b": names[j],
                        "severity": severity,
                        "description": desc,
                    })
    return warnings


# ------------------------------------------------------------------
# Indian dietary recommendations (simple demo dataset)
# ------------------------------------------------------------------
INDIAN_DIET_TIPS = {
    "diabetes": [
        "Prefer whole grains like brown rice, jowar, bajra, and ragi over white rice/refined flour.",
        "Include bitter gourd (karela), fenugreek (methi), and leafy greens regularly.",
        "Limit sweets, fried snacks, and sugary beverages like sweetened lassi or soft drinks.",
        "Eat smaller, more frequent meals to help stabilize blood sugar.",
    ],
    "hypertension": [
        "Reduce added salt, pickles (achar), papad, and packaged/processed snacks.",
        "Increase potassium-rich foods such as bananas, spinach, and coconut water.",
        "Use herbs and spices (garlic, ginger, cumin) instead of salt for flavor.",
        "Limit fried foods like samosas and pakoras; choose steamed/grilled options.",
    ],
    "weight_management": [
        "Balance plates with dal, sabzi, a moderate portion of roti/rice, and salad/curd.",
        "Choose roasted snacks (chana, makhana) over deep-fried items.",
        "Stay hydrated with water, buttermilk (chaas), or coconut water instead of sugary drinks.",
        "Practice portion control with rice and roti; load up on vegetables.",
    ],
    "general_wellness": [
        "Include a variety of dals/legumes for plant protein (moong, chana, masoor).",
        "Add seasonal fruits like guava, papaya, and citrus for fiber and vitamin C.",
        "Use healthy cooking oils in moderation (mustard, groundnut, or olive oil).",
        "Stay hydrated — aim for 8+ glasses of water daily, more in hot weather.",
    ],
}


def get_diet_tips(condition_key):
    return INDIAN_DIET_TIPS.get(condition_key, INDIAN_DIET_TIPS["general_wellness"])


# ------------------------------------------------------------------
# Reference healthy ranges (for simple flagging on dashboard)
# ------------------------------------------------------------------
HEALTHY_RANGES = {
    "steps": {"min": 7000, "ideal": 10000},
    "water_glasses": {"min": 6, "ideal": 8},
    "sleep_hours": {"min": 6, "ideal": 8},
    "heart_rate": {"min": 60, "max": 100},
}
