const SLOT_ICONS = {
  breakfast: "☕",
  meal: "🍽️",
  activity: "📍",
  evening: "🌙",
};

const CATEGORY_ICONS = {
  museum: "🏛️",
  park: "🌳",
  music: "🎵",
  theater: "🎭",
  comedy: "😂",
  landmark: "⭐",
  attraction: "⭐",
};

export default function StopCard({ stop, day }) {
  const icon = CATEGORY_ICONS[stop.category] || SLOT_ICONS[stop.slot] || "📍";
  const isIconic = stop.importance === "iconic";
  const explanation =
    stop.explanation || "This stop fits naturally into your NYC itinerary.";

  return (
    <article className={`stop-card ${isIconic ? "iconic" : ""}`}>
      <div className="stop-slot">
        {SLOT_ICONS[stop.slot] || "📍"} {stop.slot}
      </div>
      <h3>
        {icon} {stop.name}
        {isIconic ? <span className="iconic-badge">⭐ Iconic</span> : null}
      </h3>
      <p className="stop-meta">
        {stop.category} · rating {stop.rating} · {stop.importance}
      </p>
      <p className="stop-description">{explanation}</p>
      <span className="day-chip">Day {day}</span>
    </article>
  );
}
