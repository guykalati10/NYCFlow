import csv
import re
from pathlib import Path


RAW_FILE = Path("data/museums.csv")
OUTPUT_FILE = Path("data/museums_cleaned.csv")

POINT_PATTERN = re.compile(
    r"POINT\s*\(\s*(?P<longitude>-?\d+(?:\.\d+)?)\s+(?P<latitude>-?\d+(?:\.\d+)?)\s*\)"
)

OUTPUT_COLUMNS = [
    "name",
    "type",
    "category",
    "rating",
    "review_count",
    "latitude",
    "longitude",
    "price_level",
    "tourist_score",
]


def extract_coordinates(point_text: str) -> tuple[float, float] | None:
    if not point_text:
        return None

    match = POINT_PATTERN.fullmatch(point_text.strip())
    if not match:
        return None

    longitude = float(match.group("longitude"))
    latitude = float(match.group("latitude"))

    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return None

    return latitude, longitude


def clean_museums() -> list[dict]:
    cleaned_museums = []

    with RAW_FILE.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            name = (row.get("NAME") or "").strip()
            coordinates = extract_coordinates(row.get("the_geom", ""))

            if not name or coordinates is None:
                continue

            latitude, longitude = coordinates

            cleaned_museums.append(
                {
                    "name": name,
                    "type": "activity",
                    "category": "museum",
                    "rating": 4.4,
                    "review_count": 100,
                    "latitude": latitude,
                    "longitude": longitude,
                    "price_level": 2,
                    "tourist_score": 0.55,
                }
            )

    return cleaned_museums


def save_museums(museums: list[dict]) -> None:
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(museums)


def main() -> None:
    museums = clean_museums()
    save_museums(museums)

    print(f"Total rows: {len(museums)}")
    print("First 10 rows:")

    for row in museums[:10]:
        print(row)


if __name__ == "__main__":
    main()
