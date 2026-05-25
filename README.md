# NYCFlow

NYCFlow is a lightweight university AI project for generating geographically efficient multi-day New York City itineraries.

The MVP will use:

- A Genetic Algorithm as the main optimization engine
- A small Keras neural network as a helper quality-scoring model
- Latitude/longitude distances to naturally group nearby places

The daily itinerary structure is fixed:

1. Breakfast
2. Activity
3. Lunch
4. Activity
5. Activity
6. Dinner
7. Evening activity

This repository is intentionally simple so the project can move quickly from experiments to a working demo.

## Structure

```text
NYCFlow/
  data/
    places.csv
  models/
  src/
    app.py
    data_loader.py
    distance.py
    genetic_algorithm.py
    fitness.py
    quality_model.py
  README.md
  requirements.txt
  .gitignore
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Current Status

Foundation only. The Genetic Algorithm and neural network are not implemented yet.

## Next Step

Implement `src/distance.py` with Haversine distance and use it to calculate route distance between places.
