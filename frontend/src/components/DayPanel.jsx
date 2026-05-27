import StopCard from "./StopCard.jsx";

const DAY_COLORS = ["#2563eb", "#16a34a", "#dc2626", "#9333ea", "#ea580c", "#0f766e"];

export default function DayPanel({ day, colorIndex, isOpen, onToggle }) {
  const color = DAY_COLORS[colorIndex % DAY_COLORS.length];

  return (
    <section className="day-panel">
      <button
        type="button"
        className="day-toggle"
        style={{ borderLeftColor: color }}
        onClick={onToggle}
      >
        <span>Day {day.day}</span>
        <small>{day.distance_km} km</small>
      </button>

      {isOpen ? (
        <div className="day-stops">
          {day.stops.map((stop) => (
            <StopCard key={`${day.day}-${stop.slot}-${stop.name}`} stop={stop} day={day.day} />
          ))}
        </div>
      ) : null}
    </section>
  );
}
