from distance import get_place, haversine_distance, trip_day_distance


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
DISTANCE_PENALTY_PER_KM = 1.2
COMPACT_DAY_BONUS = 8.0
SPREAD_DAY_PENALTY_PER_KM = 3.0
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


def big_jump_penalty(trip: list[list[dict]]) -> float:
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

            if distance > 15:
                penalty += 140 + (distance - 15) * 15.0
            elif distance > 10:
                penalty += 60 + (distance - 10) * 8.0
            elif distance > 5:
                penalty += 20 + (distance - 5) * 4.0

    return penalty


def daily_distance_penalty(trip: list[list[dict]]) -> float:
    penalty = 0.0

    for day in trip:
        distance = trip_day_distance(day)

        if distance > 35:
            penalty += 120 + (distance - 35) * 8.0
        elif distance > 25:
            penalty += 50 + (distance - 25) * 5.0
        elif distance > 15:
            penalty += 15 + (distance - 15) * 2.5

    return penalty


def day_compactness_score(day: list[dict]) -> float:
    places = [get_place(item) for item in day]

    if not places:
        return 0.0

    center_latitude = sum(place["latitude"] for place in places) / len(places)
    center_longitude = sum(place["longitude"] for place in places) / len(places)

    distances_from_center = [
        haversine_distance(
            center_latitude,
            center_longitude,
            place["latitude"],
            place["longitude"],
        )
        for place in places
    ]
    average_spread = sum(distances_from_center) / len(distances_from_center)

    if average_spread <= 2:
        return COMPACT_DAY_BONUS

    if average_spread <= 4:
        return COMPACT_DAY_BONUS / 2

    return -(average_spread - 4) * SPREAD_DAY_PENALTY_PER_KM


def compactness_score(trip: list[list[dict]]) -> float:
    return sum(day_compactness_score(day) for day in trip)


def calculate_trip_fitness(trip: list[list[dict]], selected_interests: list[str]) -> float:
    interests = {interest.lower().strip() for interest in selected_interests}
    score = 0.0

    for day in trip:
        for item in day:
            place = get_place(item)
            score += place_score(place, interests)

    daily_distance = sum(trip_day_distance(day) for day in trip)
    score -= daily_distance * DISTANCE_PENALTY_PER_KM
    score -= daily_distance_penalty(trip)
    score -= big_jump_penalty(trip)
    score -= duplicate_penalty(trip)
    score += compactness_score(trip)

    return score
