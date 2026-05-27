export default function Logo({ compact = false }) {
  return (
    <div className={`logo-lockup ${compact ? "compact" : ""}`} aria-label="NYCFlow logo">
      <div className="logo-routes">
        <span className="route-dot route-blue">A</span>
        <span className="route-dot route-orange">F</span>
        <span className="route-dot route-green">4</span>
      </div>
      <div className="logo-word">
        NYC<span>Flow</span>
      </div>
      {!compact ? (
        <div className="logo-underline">
          <i />
          <i />
          <i />
        </div>
      ) : null}
    </div>
  );
}
