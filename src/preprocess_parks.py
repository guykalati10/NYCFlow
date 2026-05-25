import csv
import random
import re
import sys
from pathlib import Path


csv.field_size_limit(sys.maxsize)

RAW_FILE = Path("data/parks.csv")
OUTPUT_FILE = Path("data/parks_cleaned.csv")

COORDINATE_PATTERN = re.compile(r"(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)")
NAME_CANDIDATES = ["name", "Name", "NAME", "signname", "SIGNNAME", "NAME311"]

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


def find_name_column(columns: list[str]) -> str | None:
    for column in NAME_CANDIDATES:
        if column in columns:
            return column

    for column in columns:
        if "name" in column.lower():
            return column

    return None


def find_geometry_column(rows: list[dict], columns: list[str]) -> str | None:
    for column in columns:
        for row in rows[:20]:
            value = str(row.get(column, ""))
            if "MULTIPOLYGON" in value.upper():
                return column

    return None


def extract_representative_point(geometry: str) -> tuple[float, float] | None:
    if not isinstance(geometry, str) or "MULTIPOLYGON" not in geometry.upper():
        return None

    coordinate_pairs = COORDINATE_PATTERN.findall(geometry)
    if not coordinate_pairs:
        return None

    longitudes = []
    latitudes = []

    for longitude_text, latitude_text in coordinate_pairs:
        longitude = float(longitude_text)
        latitude = float(latitude_text)

        if -180 <= longitude <= 180 and -90 <= latitude <= 90:
            longitudes.append(longitude)
            latitudes.append(latitude)

    if not longitudes or not latitudes:
        return None

    latitude = sum(latitudes) / len(latitudes)
    longitude = sum(longitudes) / len(longitudes)
    return latitude, longitude


def load_raw_rows() -> tuple[list[dict], list[str]]:
    with RAW_FILE.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        return list(reader), reader.fieldnames or []


def clean_parks() -> list[dict]:
    rows, columns = load_raw_rows()
    name_column = find_name_column(columns)
    geometry_column = find_geometry_column(rows, columns)

    if name_column is None:
        raise ValueError("Could not find a park name column.")

    if geometry_column is None:
        raise ValueError("Could not find a MULTIPOLYGON geometry column.")

    cleaned_rows = []

    for row in rows:
        name = str(row.get(name_column, "")).strip()
        coordinates = extract_representative_point(str(row.get(geometry_column, "")))

        if not name or name.lower() == "nan" or coordinates is None:
            continue

        latitude, longitude = coordinates

        cleaned_rows.append(
            {
                "name": name,
                "type": "activity",
                "category": "park",
                "rating": round(random.uniform(4.0, 4.8), 2),
                "review_count": random.randint(50, 800),
                "latitude": latitude,
                "longitude": longitude,
                "price_level": 0,
                "tourist_score": round(random.uniform(0.2, 0.7), 3),
            }
        )

    return cleaned_rows


def save_parks(parks: list[dict]) -> None:
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(parks)


def main() -> None:
    random.seed(42)

    parks = clean_parks()
    save_parks(parks)

    print(f"Total rows: {len(parks)}")
    print("First 10 rows:")

    for row in parks[:10]:
        print(row)


if __name__ == "__main__":
    main()
