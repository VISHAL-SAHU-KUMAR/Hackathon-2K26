USER_ROLES = ["patient", "caregiver", "admin"]

EMERGENCY_SYMPTOMS = {
    "chest pain",
    "shortness of breath",
    "fainting",
    "severe bleeding",
    "confusion",
    "सीने में दर्द",
    "सांस लेने में तकलीफ",
    "बेहोशी",
}

MEDICATION_CONFIRMATION_MAP = {
    "yes": "taken",
    "y": "taken",
    "done": "taken",
    "taken": "taken",
    "i took it": "taken",
    "haan": "taken",
    "ha": "taken",
    "haanji": "taken",
    "yes i took it": "taken",
    "le li": "taken",
    "medicine taken": "taken",
    "no": "missed",
    "nahin": "missed",
    "nahi": "missed",
    "missed": "missed",
    "not yet": "missed",
    "skip": "missed",
    "skipped": "missed",
}

RISK_THRESHOLDS = {
    "fever_high": 101.0,
    "fever_moderate": 99.5,
    "bp_systolic_high": 160,
    "bp_systolic_moderate": 140,
    "bp_diastolic_high": 100,
    "bp_diastolic_moderate": 90,
    "sugar_high": 220,
    "sugar_moderate": 160,
    "sugar_low": 70,
}
