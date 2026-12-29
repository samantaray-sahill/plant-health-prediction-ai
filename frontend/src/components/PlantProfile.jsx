
import "./PlantHistory.css";

function formatDate(value) {
  if (!value) return "N/A";

  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? "N/A"
    : date.toLocaleString();
}

function formatCondition(value) {
  return String(value || "N/A")
    .replace(/_/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function PlantProfile({ profile }) {
  if (!profile) return null;

  if (!profile.exists) {
    return (
      <div className="history-empty-state">
        No plant profile found.
      </div>
    );
  }

  const status = String(profile.current_status || "Unknown");
  const trend = String(profile.trend || "Insufficient Data");

  const isHealthy =
    status.toLowerCase().includes("healthy");

  const confidence = Number(profile.confidence);
  const confidenceText =
    Number.isFinite(confidence)
      ? `${confidence.toFixed(2)}%`
      : "N/A";

  const profileCards = [
    {
      icon: "🪴",
      label: "Plant Identifier",
      value: profile.plant_id || "N/A",
      detail: "Unique plant record",
    },
    {
      icon: "🌱",
      label: "Plant Species",
      value: profile.species || "N/A",
      detail: "Classified species",
    },
    {
      icon: "📋",
      label: "Total Observations",
      value: profile.total_observations ?? 0,
      detail: "Recorded assessments",
    },
    {
      icon: "🎯",
      label: "Model Confidence",
      value: confidenceText,
      detail: "Latest classification confidence",
    },
  ];

  return (
    <section className="history-profile">
      <div className="history-section-header">
        <div>
          <span className="history-eyebrow">
            PLANT INTELLIGENCE
          </span>
          <h2>Plant Health Profile</h2>
          <p>
            Latest recorded condition and monitoring
            information for this plant.
          </p>
        </div>

        <span className="history-profile-icon">
          🌿
        </span>
      </div>

      <div className="history-profile-grid">
        {profileCards.map((card) => (
          <article
            className="history-profile-stat"
            key={card.label}
          >
            <div className="history-profile-stat-icon">
              {card.icon}
            </div>

            <span>{card.label}</span>
            <strong>{card.value}</strong>
            <small>{card.detail}</small>
          </article>
        ))}
      </div>

      <div className="history-condition-grid">
        <div className="history-condition-card">
          <div className="history-condition-top">
            <span>CURRENT CONDITION</span>

            <span
              className={`history-status-badge ${
                isHealthy ? "healthy" : "diseased"
              }`}
            >
              {status}
            </span>
          </div>

          <h3>
            {formatCondition(profile.current_condition)}
          </h3>

          <p>
            Most recent AI classification result
          </p>
        </div>

        <div className="history-trend-card">
          <div className="history-condition-top">
            <span>OBSERVATION TREND</span>
            <span className="history-trend-icon">↗</span>
          </div>

          <h3>{trend}</h3>

          <p>
            Rule-based summary of recorded health states,
            not a future forecast.
          </p>
        </div>
      </div>

      <div className="history-last-checked">
        <span>◷</span>
        <div>
          <small>LAST ASSESSMENT</small>
          <strong>
            {formatDate(profile.last_checked)}
          </strong>
        </div>
      </div>
    </section>
  );
}

export default PlantProfile;
