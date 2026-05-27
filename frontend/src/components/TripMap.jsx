import L from "leaflet";
import { MapContainer, Marker, Polyline, Popup, TileLayer } from "react-leaflet";

const DAY_COLORS = ["#2563eb", "#16a34a", "#dc2626", "#9333ea", "#ea580c", "#0f766e"];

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

function getMarkerIcon(stop, color) {
  const emoji = CATEGORY_ICONS[stop.category] || SLOT_ICONS[stop.slot] || "📍";

  return L.divIcon({
    className: "emoji-marker",
    html: `<div style="border-color:${color}">${emoji}</div>`,
    iconSize: [36, 36],
    iconAnchor: [18, 18],
  });
}

function getMapCenter(trip) {
  const stops = trip.flatMap((day) => day.stops);
  const latitude = stops.reduce((sum, stop) => sum + stop.latitude, 0) / stops.length;
  const longitude = stops.reduce((sum, stop) => sum + stop.longitude, 0) / stops.length;
  return [latitude, longitude];
}

export default function TripMap({ trip, onSelectStop }) {
  const center = getMapCenter(trip);

  return (
    <MapContainer center={center} zoom={12} className="trip-map" scrollWheelZoom>
      <TileLayer
        attribution="&copy; OpenStreetMap contributors"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />

      {trip.map((day, dayIndex) => {
        const color = DAY_COLORS[dayIndex % DAY_COLORS.length];
        const positions = day.stops.map((stop) => [stop.latitude, stop.longitude]);

        return (
          <div key={day.day}>
            <Polyline positions={positions} pathOptions={{ color, weight: 4 }} />
            {day.stops.map((stop) => (
              <Marker
                key={`${day.day}-${stop.slot}-${stop.name}`}
                position={[stop.latitude, stop.longitude]}
                icon={getMarkerIcon(stop, color)}
                eventHandlers={{
                  click: () => onSelectStop({ day: day.day, stop }),
                }}
              >
                <Popup>
                  <strong>{stop.name}</strong>
                  <br />
                  Day {day.day}
                  <br />
                  Slot: {stop.slot}
                  <br />
                  Category: {stop.category}
                  <br />
                  Rating: {stop.rating}
                </Popup>
              </Marker>
            ))}
          </div>
        );
      })}
    </MapContainer>
  );
}
