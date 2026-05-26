import random

from trip_structure import get_slots_for_pace


def group_places_by_type(places: list[dict]) -> dict[str, list[dict]]:
    grouped_places = {}

    for place in places:
        place_type = str(place.get("type", "")).strip().lower()
        grouped_places.setdefault(place_type, []).append(place)

    return grouped_places


def choose_random_place(candidates: list[dict], used_names: set[str], slot: str) -> dict:
    available_places = [
        place for place in candidates if place["name"].lower() not in used_names
    ]

    if not available_places:
        raise ValueError(f"Not enough unique places available for slot: {slot}")

    selected_place = random.choice(available_places)
    used_names.add(selected_place["name"].lower())
    return selected_place


def generate_random_trip(days: int, pace: str, places: list[dict]) -> list[list[dict]]:
    if days < 1:
        raise ValueError("Days must be at least 1.")

    slots = get_slots_for_pace(pace)
    places_by_type = group_places_by_type(places)
    used_names = set()
    trip = []

    for _ in range(days):
        day_plan = []

        for slot in slots:
            candidates = places_by_type.get(slot, [])
            selected_place = choose_random_place(candidates, used_names, slot)

            day_plan.append(
                {
                    "slot": slot,
                    "place": selected_place,
                }
            )

        trip.append(day_plan)

    return trip
