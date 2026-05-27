from pydantic import BaseModel, Field


class GenerateTripRequest(BaseModel):
    days: int = Field(default=2, ge=1, le=7)
    pace: str = "regular"
    interests: list[str] = []


class StopResponse(BaseModel):
    slot: str
    name: str
    category: str
    rating: float
    importance: str
    latitude: float
    longitude: float
    explanation: str


class DayResponse(BaseModel):
    day: int
    distance_km: float
    stops: list[StopResponse]


class GenerateTripResponse(BaseModel):
    trip: list[DayResponse]
    total_distance_km: float
    best_fitness: float
    fitness_history: list[float]
