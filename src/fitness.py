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
INTEREST_COVERAGE_BONUS = 2.0
INTEREST_MISSING_PENALTY = 10.0
SECOND_INTEREST_MATCH_BONUS = 0.0
ICONIC_BONUS = 2.0
ICONIC_INTEREST_SYNERGY_BONUS = 2.0
DISTANCE_PENALTY_PER_KM = 0.35
COMPACT_DAY_BONUS = 3.0
SPREAD_DAY_PENALTY_PER_KM = 0.4
DUPLICATE_PLACE_PENALTY = 15.0


def place_score(place: dict, selected_interests: set[str]) -> float:
    category = str(place.get("category", "")).lower()
    importance = str(place.get("importance", "regular")).lower()
    rating = float(place.get("rating", 0))
    category_weight = CATEGORY_WEIGHTS.get(category, 1.0)

    score = rating * category_weight

    if importance == "iconic":
        score += ICONIC_BONUS

    if category in selected_interests:
        score += INTEREST_BONUS

        if importance == "iconic":
            score += ICONIC_INTEREST_SYNERGY_BONUS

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
                penalty += 18 + (distance - 15) * 2.0
            elif distance > 10:
                penalty += 8 + (distance - 10) * 1.2
            elif distance > 5:
                penalty += 2 + (distance - 5) * 0.5

    return penalty


def daily_distance_penalty(trip: list[list[dict]]) -> float:
    penalty = 0.0

    for day in trip:
        distance = trip_day_distance(day)

        if distance > 45:
            penalty += 35 + (distance - 45) * 2.0
        elif distance > 30:
            penalty += 12 + (distance - 30) * 1.0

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

    if average_spread <= 3:
        return COMPACT_DAY_BONUS

    if average_spread <= 6:
        return COMPACT_DAY_BONUS / 2

    return -(average_spread - 6) * SPREAD_DAY_PENALTY_PER_KM


def compactness_score(trip: list[list[dict]]) -> float:
    return sum(day_compactness_score(day) for day in trip)


def interest_coverage_score(trip: list[list[dict]], selected_interests: set[str]) -> float:
    interest_counts = {interest: 0 for interest in selected_interests}

    for day in trip:
        for item in day:
            place = get_place(item)
            category = str(place.get("category", "")).lower()

            if category in interest_counts:
                interest_counts[category] += 1

    score = 0.0

    for count in interest_counts.values():
        if count == 0:
            score -= INTEREST_MISSING_PENALTY
        else:
            score += INTEREST_COVERAGE_BONUS

            if count >= 2:
                score += SECOND_INTEREST_MATCH_BONUS

    return score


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
    score += interest_coverage_score(trip, interests)

    return score
