from data_loader import load_places
from distance import trip_day_distance, trip_total_distance
from ga_optimizer import optimize_trip
from visualization import plot_fitness_progress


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
    trip, best_fitness, fitness_history = optimize_trip(
        days=days,
        pace=pace,
        selected_interests=selected_interests,
        places=places,
    )
    total_distance = trip_total_distance(trip)

    print("NYCFlow Optimized Trip Example")
    print("==============================")
    print(f"Days: {days}")
    print(f"Pace: {pace}")
    print(f"Selected interests: {', '.join(selected_interests)}")
    print_trip(trip)
    print("\nTrip Summary")
    print("-" * 40)
    print(f"Total distance: {total_distance:.2f} km")
    for day_number, day_plan in enumerate(trip, start=1):
        print(f"Day {day_number} distance: {trip_day_distance(day_plan):.2f} km")
    print(f"Best fitness: {best_fitness:.2f}")

    plot_fitness_progress(fitness_history)


if __name__ == "__main__":
    main()
