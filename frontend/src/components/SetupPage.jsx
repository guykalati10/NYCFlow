import { useState } from "react";

const INTERESTS = ["museum", "park", "music", "theater", "comedy"];

export default function SetupPage({ onGenerateTrip, loading, error }) {
  const [days, setDays] = useState(2);
  const [pace, setPace] = useState("regular");
  const [interests, setInterests] = useState(["museum", "park", "music"]);

  function toggleInterest(interest) {
    setInterests((current) =>
      current.includes(interest)
        ? current.filter((item) => item !== interest)
        : [...current, interest]
    );
  }

  function submitTrip() {
    onGenerateTrip({
      days: Number(days),
      pace,
      interests,
    });
  }

  return (
    <main className="setup-page">
      <div className="subway-line line-blue" />
      <div className="subway-line line-orange" />
      <div className="subway-line line-green" />
      <div className="subway-line line-red" />
      <div className="station-dot dot-one" />
      <div className="station-dot dot-two" />
      <div className="station-dot dot-three" />
      <div className="station-dot dot-four" />

      <section className="setup-panel">
        <div className="logo-lockup" aria-label="NYCFlow logo">
          <div className="logo-routes">
            <span className="route-dot route-blue">A</span>
            <span className="route-dot route-orange">F</span>
            <span className="route-dot route-green">4</span>
          </div>
          <div className="logo-word">
            NYC<span>Flow</span>
          </div>
          <div className="logo-underline">
            <i />
            <i />
            <i />
          </div>
        </div>
        <h1>Plan your NYC trip</h1>
        <p className="setup-copy">
          Choose your pace and interests. NYCFlow uses a Genetic Algorithm to
          optimize a multi-day route through food, landmarks, museums, parks,
          and evening experiences.
        </p>

        <div className="form-stack">
          <label>
            Number of days
            <input
              type="number"
              min="1"
              max="7"
              value={days}
              onChange={(event) => setDays(event.target.value)}
            />
          </label>

          <label>
            Pace
            <select value={pace} onChange={(event) => setPace(event.target.value)}>
              <option value="low">Low - relaxed</option>
              <option value="regular">Regular - balanced</option>
              <option value="high">High - packed</option>
            </select>
          </label>

          <div>
            <span className="field-label">Interests</span>
            <div className="chip-row">
              {INTERESTS.map((interest) => (
                <button
                  key={interest}
                  type="button"
                  className={`chip ${interests.includes(interest) ? "selected" : ""}`}
                  onClick={() => toggleInterest(interest)}
                >
                  {interest}
                </button>
              ))}
            </div>
          </div>

          {error ? <div className="error-box">{error}</div> : null}

          <button
            type="button"
            className="primary-button"
            onClick={submitTrip}
            disabled={loading}
          >
            {loading ? "Optimizing..." : "Generate Trip"}
          </button>
        </div>
      </section>
    </main>
  );
}
