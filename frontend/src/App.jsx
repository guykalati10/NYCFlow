import { useState } from "react";
import { generateTrip } from "./api.js";
import SetupPage from "./components/SetupPage.jsx";
import ResultsPage from "./components/ResultsPage.jsx";

export default function App() {
  const [page, setPage] = useState("setup");
  const [tripResult, setTripResult] = useState(null);
  const [tripSettings, setTripSettings] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleGenerateTrip(settings) {
    setLoading(true);
    setError("");

    try {
      const result = await generateTrip(settings);
      setTripResult(result);
      setTripSettings(settings);
      setPage("results");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  function handleNewTrip() {
    setTripResult(null);
    setTripSettings(null);
    setError("");
    setPage("setup");
  }

  if (page === "results" && tripResult) {
    return (
      <ResultsPage
        result={tripResult}
        settings={tripSettings}
        onNewTrip={handleNewTrip}
      />
    );
  }

  return (
    <SetupPage
      onGenerateTrip={handleGenerateTrip}
      loading={loading}
      error={error}
    />
  );
}
