from pathlib import Path
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.schemas import GenerateTripRequest, GenerateTripResponse


ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
sys.path.append(str(SRC_DIR))

from data_loader import load_places  # noqa: E402
from distance import trip_day_distance, trip_total_distance  # noqa: E402
from ga_optimizer import optimize_trip  # noqa: E402


app = FastAPI(title="NYCFlow API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def generate_place_explanation(place: dict, day_number: int, interests: list[str]) -> str:
    return (
        f"{place['name']} fits Day {day_number} as part of a balanced NYC route "
        "based on your selected trip preferences."
    )


def serialize_trip(
    trip: list[list[dict]],
    interests: list[str],
) -> list[dict]:
    serialized_days = []

    for day_number, day_plan in enumerate(trip, start=1):
        stops = []

        for item in day_plan:
            place = item["place"]
            stops.append(
                {
                    "slot": item["slot"],
                    "name": place["name"],
                    "category": place["category"],
                    "rating": float(place["rating"]),
                    "importance": place.get("importance", "regular"),
                    "latitude": float(place["latitude"]),
                    "longitude": float(place["longitude"]),
                    "explanation": generate_place_explanation(
                        place,
                        day_number,
                        interests,
                    ),
                }
            )

        serialized_days.append(
            {
                "day": day_number,
                "distance_km": round(trip_day_distance(day_plan), 2),
                "stops": stops,
            }
        )

    return serialized_days


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/generate-trip", response_model=GenerateTripResponse)
def generate_trip(request: GenerateTripRequest) -> dict:
    places = load_places()
    trip, best_fitness, fitness_history = optimize_trip(
        days=request.days,
        pace=request.pace,
        selected_interests=request.interests,
        places=places,
    )

    return {
        "trip": serialize_trip(trip, request.interests),
        "total_distance_km": round(trip_total_distance(trip), 2),
        "best_fitness": round(float(best_fitness), 2),
        "fitness_history": [float(value) for value in fitness_history],
    }
