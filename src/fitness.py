from distance import get_place, haversine_distance, trip_total_distance


CATEGORY_WEIGHTS = {
    "attraction": 3.0,
    "landmark": 3.0,
    "museum": 2.2,
    "park": 2.0,
    "theater": 2.0,
    "music": 1.8,
    "comedy": 1.8,
    "evening_walk": 1.5,
    "food": 1.0,
}

INTEREST_BONUS = 2.0
DISTANCE_PENALTY_PER_KM = 0.12
LARGE_JUMP_KM = 7.0
LARGE_JUMP_PENALTY_PER_KM = 0.8
DUPLICATE_PLACE_PENALTY = 15.0


def place_score(place: dict, selected_interests: set[str]) -> float:
    category = str(place.get("category", "")).lower()
    rating = float(place.get("rating", 0))
    category_weight = CATEGORY_WEIGHTS.get(category, 1.0)

    score = rating * category_weight

    if category in selected_interests:
        score += INTEREST_BONUS

    return score


def duplicate_penalty(trip: list[list[dict]]) -> float:
    seen_names = set()
    duplicate_count = 0

    for day in trip:
        for item in day:
            place = get_place(item)
            name = str(place.get("name", "")).lower().strip()

            if name in seen_names:
                duplicate_count += 1
            else:
                seen_names.add(name)

    return duplicate_count * DUPLICATE_PLACE_PENALTY


def large_jump_penalty(trip: list[list[dict]]) -> float:
    penalty = 0.0

    for day in trip:
        for index in range(len(day) - 1):
            current_place = get_place(day[index])
            next_place = get_place(day[index + 1])

            distance = haversine_distance(
                current_place["latitude"],
                current_place["longitude"],
                next_place["latitude"],
                next_place["longitude"],
            )

            if distance > LARGE_JUMP_KM:
                penalty += (distance - LARGE_JUMP_KM) * LARGE_JUMP_PENALTY_PER_KM

    return penalty


def calculate_trip_fitness(trip: list[list[dict]], selected_interests: list[str]) -> float:
    interests = {interest.lower().strip() for interest in selected_interests}
    score = 0.0

    for day in trip:
        for item in day:
            place = get_place(item)
            score += place_score(place, interests)

    total_distance = trip_total_distance(trip)
    score -= total_distance * DISTANCE_PENALTY_PER_KM
    score -= large_jump_penalty(trip)
    score -= duplicate_penalty(trip)

    return score
