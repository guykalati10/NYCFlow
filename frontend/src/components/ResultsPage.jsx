import { useState } from "react";
import DayPanel from "./DayPanel.jsx";
import StopCard from "./StopCard.jsx";
import TripMap from "./TripMap.jsx";

export default function ResultsPage({ result, settings, onNewTrip }) {
  const [openDay, setOpenDay] = useState(null);
  const [selectedStop, setSelectedStop] = useState(null);

  return (
    <main className="results-page">
      <nav className="topbar">
        <div className="brand">NYCFlow</div>
        <button type="button" className="nav-button" onClick={onNewTrip}>
          Plan a new trip
        </button>
      </nav>

      <section className="results-layout">
        <aside className="itinerary-panel">
          <div className="summary-header">
            <h1>Your itinerary</h1>
            <p>
              {settings.days} day(s) · {settings.pace} pace · interests:{" "}
              {settings.interests.length ? settings.interests.join(", ") : "none"}
            </p>
          </div>

          <div className="metrics-grid">
            <MetricCard label="Total distance" value={`${result.total_distance_km} km`} />
            <MetricCard label="Best fitness" value={result.best_fitness} />
            <MetricCard
              label="Places"
              value={result.trip.reduce((total, day) => total + day.stops.length, 0)}
            />
            <MetricCard label="Days" value={result.trip.length} />
          </div>

          <div className="distance-strip">
            {result.trip.map((day) => (
              <div key={day.day} className="distance-pill">
                Day {day.day}: {day.distance_km} km
              </div>
            ))}
          </div>

          {selectedStop ? (
            <section className="selected-stop">
              <div className="section-label">Selected place</div>
              <StopCard stop={selectedStop.stop} day={selectedStop.day} />
            </section>
          ) : null}

          <div className="day-list">
            {result.trip.map((day, index) => (
              <DayPanel
                key={day.day}
                day={day}
                colorIndex={index}
                isOpen={openDay === day.day}
                onToggle={() => setOpenDay(openDay === day.day ? null : day.day)}
              />
            ))}
          </div>

          <details className="fitness-panel">
            <summary>Fitness progress</summary>
            <div className="fitness-history">
              Final fitness:{" "}
              {result.fitness_history[result.fitness_history.length - 1]?.toFixed(2)}
            </div>
          </details>
        </aside>

        <section className="map-panel">
          <TripMap trip={result.trip} onSelectStop={setSelectedStop} />
        </section>
      </section>
    </main>
  );
}

function MetricCard({ label, value }) {
  return (
    <div className="metric-card">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}
