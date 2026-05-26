from data_loader import load_places
from trip_generator import generate_random_trip


def format_place(place: dict) -> str:
    return (
        f"{place['name']} "
        f"({place['category']}, rating {place['rating']}, "
        f"tourist score {place['tourist_score']})"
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
    places = load_places()
    trip = generate_random_trip(days=2, pace="regular", places=places)

    print("NYCFlow Random Trip Example")
    print("===========================")
    print_trip(trip)


if __name__ == "__main__":
    main()
