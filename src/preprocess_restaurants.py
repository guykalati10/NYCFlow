import csv
import random
from pathlib import Path


RAW_FILE = Path("data/google_maps_restaurants(cleaned).csv")
OUTPUT_FILE = Path("data/restaurants_cleaned.csv")

BREAKFAST_KEYWORDS = [
    "bagel",
    "bakery",
    "coffee",
    "cafe",
    "brunch",
    "pancake",
    "donut",
    "breakfast",
]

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


def to_float(value: str) -> float | None:
    if value is None or value.strip() == "":
        return None

    try:
        return float(value)
    except ValueError:
        return None


def is_breakfast_name(name: str) -> bool:
    normalized_name = name.lower()
    return any(keyword in normalized_name for keyword in BREAKFAST_KEYWORDS)


def load_raw_restaurants() -> list[dict]:
    restaurants = []

    with RAW_FILE.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            name = (row.get("Name") or "").strip()
            rating = to_float(row.get("Rating"))
            review_count = to_float(row.get("Rating Count"))
            price_level = to_float(row.get("Price Category"))
            latitude = to_float(row.get("Lat"))
            longitude = to_float(row.get("Lon"))

            if not name or rating is None or latitude is None or longitude is None:
                continue

            restaurants.append(
                {
                    "name": name,
                    "rating": rating,
                    "review_count": int(review_count or 0),
                    "latitude": latitude,
                    "longitude": longitude,
                    "price_level": int(price_level or 0),
                }
            )

    return restaurants


def remove_duplicates(restaurants: list[dict]) -> list[dict]:
    unique_restaurants = []
    seen = set()

    for restaurant in restaurants:
        key = (
            restaurant["name"].lower(),
            round(restaurant["latitude"], 6),
            round(restaurant["longitude"], 6),
        )

        if key in seen:
            continue

        seen.add(key)
        unique_restaurants.append(restaurant)

    return unique_restaurants


def add_output_fields(restaurants: list[dict], restaurant_type: str) -> list[dict]:
    cleaned = []

    for restaurant in restaurants:
        cleaned.append(
            {
                "name": restaurant["name"],
                "type": restaurant_type,
                "category": "food",
                "rating": restaurant["rating"],
                "review_count": restaurant["review_count"],
                "latitude": restaurant["latitude"],
                "longitude": restaurant["longitude"],
                "price_level": restaurant["price_level"],
                "tourist_score": round(random.uniform(0.1, 0.9), 3),
            }
        )

    return cleaned


def save_restaurants(restaurants: list[dict]) -> None:
    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(restaurants)


def main() -> None:
    random.seed(42)

    restaurants = load_raw_restaurants()
    restaurants.sort(key=lambda item: item["rating"], reverse=True)
    restaurants = remove_duplicates(restaurants)

    breakfast_candidates = [
        restaurant for restaurant in restaurants if is_breakfast_name(restaurant["name"])
    ]
    breakfast_restaurants = breakfast_candidates[:100]

    breakfast_names = {restaurant["name"].lower() for restaurant in breakfast_restaurants}
    meal_candidates = [
        restaurant
        for restaurant in restaurants
        if restaurant["name"].lower() not in breakfast_names
        and not is_breakfast_name(restaurant["name"])
    ]
    meal_restaurants = meal_candidates[:200]

    cleaned_restaurants = add_output_fields(breakfast_restaurants, "breakfast")
    cleaned_restaurants += add_output_fields(meal_restaurants, "meal")

    save_restaurants(cleaned_restaurants)

    breakfast_count = sum(row["type"] == "breakfast" for row in cleaned_restaurants)
    meal_count = sum(row["type"] == "meal" for row in cleaned_restaurants)

    print(f"Total rows: {len(cleaned_restaurants)}")
    print(f"Breakfast rows: {breakfast_count}")
    print(f"Meal rows: {meal_count}")
    print("First 10 rows:")

    for row in cleaned_restaurants[:10]:
        print(row)


if __name__ == "__main__":
    main()
