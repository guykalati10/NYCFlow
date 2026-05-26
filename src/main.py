from data_loader import load_places
from distance import trip_total_distance
from fitness import calculate_trip_fitness
from trip_generator import generate_random_trip


def format_place(place: dict) -> str:
    return (
        f"{place['name']} "
        f"({place['category']}, rating {place['rating']})"
    )


def print_trip(trip: list[list[dict]]) -> None:
    for day_number, day_plan in enumerate(trip, start=1):
        print(f"\nDay {day_number}")
        print("-" * 40)

        for item in day_plan:
            slot = item["slot"].replace("_", " ").title()
            place = item["place"]
            print(f"{slot}: {format_place(place)}")


def main() -> None:
    days = 2
    pace = "regular"
    selected_interests = ["museum", "park", "music"]

    places = load_places()
    trip = generate_random_trip(days=days, pace=pace, places=places)
    total_distance = trip_total_distance(trip)
    fitness_score = calculate_trip_fitness(trip, selected_interests)

    print("NYCFlow Random Trip Example")
    print("===========================")
    print(f"Days: {days}")
    print(f"Pace: {pace}")
    print(f"Selected interests: {', '.join(selected_interests)}")
    print_trip(trip)
    print("\nTrip Summary")
    print("-" * 40)
    print(f"Total distance: {total_distance:.2f} km")
    print(f"Fitness score: {fitness_score:.2f}")


if __name__ == "__main__":
    main()
