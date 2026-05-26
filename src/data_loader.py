from pathlib import Path
import csv

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "places.csv"

NUMERIC_FIELDS = {
    "rating": float,
    "review_count": int,
    "latitude": float,
    "longitude": float,
    "price_level": int,
    "tourist_score": float,
}


def safe_float(value: str, default: float = 0.0) -> float:
    try:
        if value is None or str(value).strip() == "":
            return default
        return float(value)
    except ValueError:
        return default


def safe_int(value: str, default: int = 0) -> int:
    try:
        if value is None or str(value).strip() == "":
            return default
        return int(float(value))
    except ValueError:
        return default


def convert_numeric_fields(row: dict) -> dict:
    converted = dict(row)
    converted["importance"] = str(row.get("importance", "regular") or "regular").strip()

    for field, field_type in NUMERIC_FIELDS.items():
        if field_type is int:
            converted[field] = safe_int(row.get(field, ""))
        else:
            converted[field] = safe_float(row.get(field, ""))

    return converted


def load_places(path: Path = DATA_PATH) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return [convert_numeric_fields(row) for row in reader]
