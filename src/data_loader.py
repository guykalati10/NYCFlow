from pathlib import Path
import csv

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "places.csv"


def load_places(path: Path = DATA_PATH) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))
