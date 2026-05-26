import csv
import os
import random
import re


INPUT_FILES = [
    "data/restaurants_cleaned.csv",
    "data/museums_cleaned.csv",
    "data/tourist_attractions_cleaned.csv",
    "data/evening_cleaned.csv",
]

PARKS_FILE = "data/parks_cleaned.csv"
OUTPUT_FILE = "data/places.csv"

FINAL_COLUMNS = [
    "name",
    "type",
    "category",
    "rating",
    "review_count",
    "latitude",
    "longitude",
    "price_level",
    "tourist_score",
    "importance",
]

ICONIC_NAMES = {
    "central park",
    "museum of modern art",
    "museum of modern art moma",
    "times square",
    "times square evening lights",
    "statue of liberty",
    "empire state building",
    "brooklyn bridge",
    "rockefeller center",
    "one world trade center",
    "911 memorial museum",
    "national september 11 memorial museum at the world trade center",
    "new york public library",
    "madison square garden",
    "radio city music hall",
    "lincoln center for the performing arts",
    "broadway theatre district",
}

CATEGORY_PRIORITY = {
    "attraction": 8,
    "landmark": 7,
    "museum": 6,
    "park": 5,
    "evening": 4,
    "music": 3,
    "nightlife": 2,
    "food": 1,
}


def safe_float(value, default=0.0):
    try:
        if value is None or str(value).strip() == "":
            return default
        return float(value)
    except ValueError:
        return default


def safe_int(value, default=0):
    try:
        if value is None or str(value).strip() == "":
            return default
        return int(float(value))
    except ValueError:
        return default


def normalize_name(name):
    name = name.lower().strip()
    name = re.sub(r"\bmoma\b", "museum of modern art", name)
    name = re.sub(r"[^\w\s]", "", name)
    name = re.sub(r"\s+", " ", name)
    name = name.replace("museum of modern art museum of modern art", "museum of modern art")
    return name


def is_valid_coordinate(latitude, longitude):
    return 40.3 <= latitude <= 41.0 and -74.3 <= longitude <= -73.6


def clean_row(row):
    name = str(row.get("name", "")).strip()
    place_type = str(row.get("type", "")).strip()
    category = str(row.get("category", "")).strip()
    latitude = safe_float(row.get("latitude"))
    longitude = safe_float(row.get("longitude"))

    if not name or not place_type or not category:
        return None

    if not is_valid_coordinate(latitude, longitude):
        return None

    return {
        "name": name,
        "type": place_type,
        "category": category,
        "rating": safe_float(row.get("rating")),
        "review_count": safe_int(row.get("review_count")),
        "latitude": latitude,
        "longitude": longitude,
        "price_level": safe_int(row.get("price_level")),
        "tourist_score": safe_float(row.get("tourist_score")),
        "importance": (
            "iconic"
            if normalize_name(name) in ICONIC_NAMES
            else str(row.get("importance", "regular") or "regular").strip()
        ),
    }


def category_priority(row):
    category = row["category"].lower()
    place_type = row["type"].lower()
    return max(
        CATEGORY_PRIORITY.get(category, 0),
        CATEGORY_PRIORITY.get(place_type, 0),
    )


def should_replace(existing_row, new_row):
    existing_priority = category_priority(existing_row)
    new_priority = category_priority(new_row)

    if new_priority != existing_priority:
        return new_priority > existing_priority

    return new_row["rating"] > existing_row["rating"]


def load_dataset(path):
    rows = []

    if not os.path.exists(path):
        print(f"{path}: 0 rows loaded (file not found)")
        return rows

    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            cleaned = clean_row(row)
            if cleaned is not None:
                rows.append(cleaned)

    print(f"{path}: {len(rows)} rows loaded")
    return rows


def load_top_parks(path, limit=100):
    rows = load_dataset(path)
    parks_by_name = {}

    for row in rows:
        if row["category"].lower() != "park":
            continue

        normalized_name = normalize_name(row["name"])

        if normalized_name not in parks_by_name:
            parks_by_name[normalized_name] = row
            continue

        existing = parks_by_name[normalized_name]
        if (row["rating"], row["review_count"]) > (
            existing["rating"],
            existing["review_count"],
        ):
            parks_by_name[normalized_name] = row

    parks = list(parks_by_name.values())
    parks.sort(
        key=lambda row: (row["rating"], row["review_count"]),
        reverse=True,
    )
    limited_parks = parks[:limit]

    print(f"{path}: {len(limited_parks)} parks kept after top-{limit} filter")
    return limited_parks


def merge_rows(rows, places_by_name):
    for row in rows:
        normalized_name = normalize_name(row["name"])

        if normalized_name not in places_by_name:
            places_by_name[normalized_name] = row
            continue

        if should_replace(places_by_name[normalized_name], row):
            places_by_name[normalized_name] = row


def count_by(rows, column):
    counts = {}

    for row in rows:
        value = row[column]
        counts[value] = counts.get(value, 0) + 1

    return counts


def save_places(rows):
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FINAL_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def main():
    random.seed(42)

    places_by_name = {}

    for path in INPUT_FILES:
        rows = load_dataset(path)
        merge_rows(rows, places_by_name)

    parks = load_top_parks(PARKS_FILE)
    merge_rows(parks, places_by_name)

    final_rows = list(places_by_name.values())
    random.shuffle(final_rows)
    save_places(final_rows)

    print(f"Final row count: {len(final_rows)}")
    print("Count by type:")
    for place_type, count in sorted(count_by(final_rows, "type").items()):
        print(f"  {place_type}: {count}")

    print("Count by category:")
    for category, count in sorted(count_by(final_rows, "category").items()):
        print(f"  {category}: {count}")

    print("First 10 rows:")
    for row in final_rows[:10]:
        print(row)


if __name__ == "__main__":
    main()
