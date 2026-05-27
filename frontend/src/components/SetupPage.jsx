import { useState } from "react";
import Logo from "./Logo.jsx";

const INTERESTS = ["museum", "park", "music", "theater", "comedy"];

export default function SetupPage({ onGenerateTrip, loading, error }) {
  const [days, setDays] = useState(3);
  const [pace, setPace] = useState("regular");
  const [interests, setInterests] = useState([]);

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
        <Logo />
        <h1>Plan your NYC trip</h1>
        <p className="setup-copy">
          Choose your pace and interests. NYCFlow uses a Genetic Algorithm to
          optimize a multi-day route through food, landmarks, museums, parks,
          and evening experiences.
        </p>

        <div className="form-stack">
          <label>
            Number of days
            <select
              value={days}
              onChange={(event) => setDays(Number(event.target.value))}
            >
              <option value={1}>1 day</option>
              <option value={2}>2 days</option>
              <option value={3}>3 days</option>
              <option value={4}>4 days</option>
              <option value={5}>5 days</option>
            </select>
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
