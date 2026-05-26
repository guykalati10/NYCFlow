import math


def get_place(item: dict) -> dict:
    return item.get("place", item)


def haversine_distance(lat1, lon1, lat2, lon2) -> float:
    earth_radius_km = 6371

    lat1_rad = math.radians(float(lat1))
    lon1_rad = math.radians(float(lon1))
    lat2_rad = math.radians(float(lat2))
    lon2_rad = math.radians(float(lon2))

    lat_diff = lat2_rad - lat1_rad
    lon_diff = lon2_rad - lon1_rad

    a = (
        math.sin(lat_diff / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(lon_diff / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius_km * c


def trip_day_distance(day: list[dict]) -> float:
    total_distance = 0.0

    for index in range(len(day) - 1):
        current_place = get_place(day[index])
        next_place = get_place(day[index + 1])

        total_distance += haversine_distance(
            current_place["latitude"],
            current_place["longitude"],
            next_place["latitude"],
            next_place["longitude"],
        )

    return total_distance


def trip_total_distance(trip: list[list[dict]]) -> float:
    return sum(trip_day_distance(day) for day in trip)
