import { useState } from "react";
import DayPanel from "./DayPanel.jsx";
import Logo from "./Logo.jsx";
import StopCard from "./StopCard.jsx";
import TripMap from "./TripMap.jsx";
import {
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function ResultsPage({ result, settings, onNewTrip }) {
  const [openDay, setOpenDay] = useState(null);
  const [fitnessOpen, setFitnessOpen] = useState(false);
  const [selectedStop, setSelectedStop] = useState(null);
  const dayLabel = settings.days === 1 ? "1 day" : `${settings.days} days`;
  const fitnessData = result.fitness_history.map((fitness, index) => ({
    generation: index + 1,
    fitness,
  }));

  return (
    <main className="results-page">
      <div className="subway-line line-blue" />
      <div className="subway-line line-orange" />
      <div className="subway-line line-green" />
      <div className="subway-line line-red" />
      <div className="station-dot dot-one" />
      <div className="station-dot dot-two" />
      <div className="station-dot dot-three" />

      <nav className="topbar">
        <Logo compact />
        <button type="button" className="nav-button" onClick={onNewTrip}>
          Plan a new trip
        </button>
      </nav>

      <section className="results-layout">
        <aside className="itinerary-panel">
          <div className="summary-header">
            <h1>Your itinerary</h1>
            <p>
              {dayLabel} · {settings.pace} pace · interests:{" "}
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
            <MetricCard label="Days" value={dayLabel} />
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

          <section className="fitness-panel">
            <button
              type="button"
              className="fitness-toggle"
              onClick={() => setFitnessOpen((current) => !current)}
            >
              <span>Fitness Progress</span>
              <small>{fitnessOpen ? "Hide" : "Show"}</small>
            </button>

            {fitnessOpen ? (
            <div className="fitness-chart">
              <ResponsiveContainer width="100%" height={220}>
                <LineChart data={fitnessData} margin={{ top: 8, right: 12, bottom: 8, left: -12 }}>
                  <XAxis dataKey="generation" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} width={42} />
                  <Tooltip
                    formatter={(value) => [Number(value).toFixed(2), "Best fitness"]}
                    labelFormatter={(label) => `Generation ${label}`}
                  />
                  <Line
                    type="monotone"
                    dataKey="fitness"
                    stroke="#2563eb"
                    strokeWidth={3}
                    dot={false}
                    activeDot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
            </div>
            ) : null}
          </section>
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
