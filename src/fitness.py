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


def day_center(day: list[dict]) -> tuple[float, float] | None:
    places = [get_place(item) for item in day]

    if not places:
        return None

    center_latitude = sum(place["latitude"] for place in places) / len(places)
    center_longitude = sum(place["longitude"] for place in places) / len(places)
    return center_latitude, center_longitude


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

            if distance > 12:
                penalty += 45 + (distance - 12) * 6
            elif distance > 8:
                penalty += 18 + (distance - 8) * 3
            elif distance > 5:
                penalty += 6 + (distance - 5) * 1.5

    return penalty


def daily_distance_penalty(trip: list[list[dict]]) -> float:
    penalty = 0.0

    for day in trip:
        distance = trip_day_distance(day)

        if distance > 30:
            penalty += 70 + (distance - 30) * 8
        elif distance > 22:
            penalty += 28 + (distance - 22) * 4
        elif distance > 15:
            penalty += 10 + (distance - 15) * 1.5

    return penalty


def day_compactness_score(day: list[dict]) -> float:
    places = [get_place(item) for item in day]

    if not places:
        return 0.0

    center = day_center(day)
    center_latitude, center_longitude = center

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


def day_outlier_penalty(trip: list[list[dict]]) -> float:
    penalty = 0.0

    for day in trip:
        center = day_center(day)

        if center is None:
            continue

        center_latitude, center_longitude = center

        for item in day:
            place = get_place(item)
            distance = haversine_distance(
                center_latitude,
                center_longitude,
                place["latitude"],
                place["longitude"],
            )

            if distance > 10:
                penalty += 60
            elif distance > 7:
                penalty += 25
            elif distance > 4:
                penalty += 8

    return penalty


def day_center_overlap_penalty(trip: list[list[dict]]) -> float:
    centers = [day_center(day) for day in trip]
    centers = [center for center in centers if center is not None]
    penalty = 0.0

    for first_index in range(len(centers)):
        for second_index in range(first_index + 1, len(centers)):
            first_latitude, first_longitude = centers[first_index]
            second_latitude, second_longitude = centers[second_index]
            distance = haversine_distance(
                first_latitude,
                first_longitude,
                second_latitude,
                second_longitude,
            )

            if distance < 1.0:
                penalty += 4
            elif distance < 2.0:
                penalty += 2

    return penalty


def cross_day_place_overlap_penalty(trip: list[list[dict]]) -> float:
    penalty = 0.0

    for first_day_index in range(len(trip)):
        first_day_places = [get_place(item) for item in trip[first_day_index]]

        for second_day_index in range(first_day_index + 1, len(trip)):
            second_day_places = [get_place(item) for item in trip[second_day_index]]

            for first_place in first_day_places:
                for second_place in second_day_places:
                    distance = haversine_distance(
                        first_place["latitude"],
                        first_place["longitude"],
                        second_place["latitude"],
                        second_place["longitude"],
                    )

                    if distance < 0.5:
                        penalty += 1
                    elif distance < 1.0:
                        penalty += 0.5

    return penalty


def isolated_food_stop_penalty(trip: list[list[dict]]) -> float:
    penalty = 0.0

    for day in trip:
        places = [get_place(item) for item in day]
        non_food_places = [
            place
            for place in places
            if str(place.get("type", "")).lower() not in {"breakfast", "meal"}
        ]

        if not non_food_places:
            continue

        center_latitude = sum(place["latitude"] for place in non_food_places) / len(
            non_food_places
        )
        center_longitude = sum(place["longitude"] for place in non_food_places) / len(
            non_food_places
        )

        for place in places:
            place_type = str(place.get("type", "")).lower()

            if place_type not in {"breakfast", "meal"}:
                continue

            distance = haversine_distance(
                center_latitude,
                center_longitude,
                place["latitude"],
                place["longitude"],
            )

            if distance > 8:
                penalty += 45
            elif distance > 5:
                penalty += 20
            elif distance > 3:
                penalty += 8

    return penalty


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
    score -= day_outlier_penalty(trip)
    score -= duplicate_penalty(trip)
    score -= day_center_overlap_penalty(trip)
    score -= isolated_food_stop_penalty(trip)
    score += compactness_score(trip)
    score += interest_coverage_score(trip, interests)

    return score
