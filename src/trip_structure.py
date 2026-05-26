ALLOWED_PACES = ["low", "regular", "high"]

PACE_STRUCTURES = {
    "low": [
        "breakfast",
        "activity",
        "meal",
        "activity",
        "meal",
        "evening",
    ],
    "regular": [
        "breakfast",
        "activity",
        "meal",
        "activity",
        "activity",
        "meal",
        "evening",
    ],
    "high": [
        "breakfast",
        "activity",
        "activity",
        "meal",
        "activity",
        "activity",
        "meal",
        "evening",
    ],
}


def get_slots_for_pace(pace: str) -> list[str]:
    normalized_pace = pace.lower().strip()

    if normalized_pace not in PACE_STRUCTURES:
        raise ValueError(f"Invalid pace: {pace}. Allowed paces: {ALLOWED_PACES}")

    return PACE_STRUCTURES[normalized_pace]
