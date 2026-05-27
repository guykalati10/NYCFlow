# NYCFlow

NYCFlow is an AI-powered New York City trip planner for first-time visitors.

The system generates multi-day itineraries using a Genetic Algorithm that balances:

- geographically efficient daily routes
- highly rated NYC places
- iconic tourist experiences
- selected user interests
- fixed trip structure by pace

The current app uses a React frontend, a FastAPI backend, and the existing Python optimization engine in `src/`.

## Features

- Multi-day NYC itinerary generation
- Pace options: `low`, `regular`, `high`
- Interest selection: `museum`, `park`, `music`, `theater`, `comedy`
- Genetic Algorithm route optimization with PyGAD
- Haversine distance calculations from latitude/longitude
- Fitness scoring for ratings, interests, iconic places, compact routes, and route quality
- React Leaflet interactive map
- Route lines and emoji markers by stop type/category
- OpenAI-generated one-sentence stop explanations, with safe fallback
- Streamlit UI kept as a fallback prototype

## Architecture

```text
NYCFlow/
  data/
    places.csv
    *_cleaned.csv

  src/
    data_loader.py
    distance.py
    fitness.py
    ga_optimizer.py
    trip_structure.py
    trip_generator.py
    app.py              # Streamlit fallback

  backend/
    main.py             # FastAPI app
    schemas.py

  frontend/
    package.json
    src/
      App.jsx
      api.js
      components/
      styles.css

  requirements.txt
  README.md
```

## Main Flow

```text
React frontend
  -> FastAPI backend
  -> existing Python GA engine in src/
  -> optimized itinerary JSON
  -> React itinerary + map display
```

The backend imports the existing optimizer from `src/` without restructuring it.

## Setup

Create and activate a Python virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Install frontend dependencies:

```bash
cd frontend
npm install
```

## Environment Variables

Create a `.env` file in the project root:

```text
NYCFlow/.env
```

Add:

```env
OPENAI_API_KEY=your_api_key_here
```

If no API key is provided, the backend returns fallback explanations.

## Run The App

Start the backend from the project root:

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in a second terminal:

```bash
cd frontend
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## API

### `POST /generate-trip`

Request:

```json
{
  "days": 3,
  "pace": "regular",
  "interests": ["museum", "park", "music"]
}
```

Response includes:

- optimized trip by day
- stops with coordinates and explanations
- total distance
- best fitness score
- fitness history

## OpenAI Test Script

To test OpenAI separately from the backend:

```bash
python test_openai.py
```

This checks whether `OPENAI_API_KEY` is loaded and whether `gpt-5-mini` returns visible text through the Responses API.

## Streamlit Fallback

The older Streamlit UI is still available:

```bash
streamlit run src/app.py
```

The React + FastAPI version is the main app.

## Notes

- The Genetic Algorithm is the core AI component.
- OpenAI is used only after optimization to generate short explanations.
- OpenAI is not used during fitness scoring or GA evolution.
- The neural network helper model is not part of the current finished MVP.
