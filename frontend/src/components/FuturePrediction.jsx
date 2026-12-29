
import { useState } from "react";
import "./FuturePrediction.css";

function formatDate(timestamp) {
  if (!timestamp) return "Unknown";

  const date = new Date(timestamp);

  return Number.isNaN(date.getTime())
    ? "Unknown"
    : date.toLocaleString();
}

function formatCondition(value) {
  return String(value || "Unknown")
    .replace(/_/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function FuturePrediction() {
  const [plantId, setPlantId] = useState("");
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const predictFuture = async (event) => {
    event?.preventDefault();

    const cleanPlantId = plantId.trim();

    if (!cleanPlantId) {
      setError("Please enter a Plant ID.");
      setPrediction(null);
      return;
    }

    setLoading(true);
    setError("");
    setPrediction(null);

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/plants/${encodeURIComponent(
          cleanPlantId
        )}/future-prediction`
      );

      const data = await response.json();

      if (!response.ok) {
        if (
          response.status === 400 &&
          data.detail &&
          typeof data.detail === "object"
        ) {
          const detail = data.detail;

          setError(
            `${detail.message || "Insufficient observations."} ` +
            `Current observations: ${
              detail.current_observations ?? "Unknown"
            }. Additional observations needed: ${
              detail.additional_observations_needed ?? "Unknown"
            }.`
          );
        } else if (typeof data.detail === "string") {
          setError(data.detail);
        } else {
          setError("Unable to generate future prediction.");
        }

        return;
      }

      setPrediction(data);
    } catch (err) {
      console.error("Future prediction error:", err);
      setError(
        "Could not connect to the backend. Please ensure FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const historyUsed = prediction?.history_used || [];

  const nextCondition = formatCondition(
    prediction?.predicted_next_condition
  );

  const isHealthy =
    nextCondition.toLowerCase() === "healthy";

  const rawScore = Number(prediction?.diseased_class_score);

  const score =
    prediction &&
    prediction.diseased_class_score !== null &&
    prediction.diseased_class_score !== undefined &&
    Number.isFinite(rawScore)
      ? Math.max(0, Math.min(100, rawScore * 100))
      : null;

  const summaryCards = prediction
    ? [
        {
          icon: "🪴",
          label: "Plant Identifier",
          value: prediction.plant_id || "N/A",
          detail: "Selected plant",
        },
        {
          icon: "🌱",
          label: "Species",
          value: prediction.species || "N/A",
          detail: "Recorded plant species",
        },
        {
          icon: "📋",
          label: "Total Observations",
          value: prediction.total_observations ?? "N/A",
          detail: "Available history",
        },
        {
          icon: "🧠",
          label: "Observations Used",
          value: prediction.observations_used ?? "N/A",
          detail: "Temporal input sequence",
        },
      ]
    : [];

  return (
    <div className="fp-page">
      {/* PAGE HEADER */}
      <div className="fp-page-header">
        <div>
          <span className="fp-eyebrow">
            TEMPORAL INTELLIGENCE
          </span>

          <h1>Future Plant Condition</h1>

          <p>
            Explore an experimental estimate of the
            next recorded health state using recent
            plant observations.
          </p>
        </div>

        <div className="fp-header-icon">🧠</div>
      </div>

      {/* SEARCH CARD */}
      <section className="fp-search-card">
        <div className="fp-section-heading">
          <div className="fp-heading-icon">✦</div>

          <div>
            <span className="fp-eyebrow">
              START A PREDICTION
            </span>
            <h2>Temporal Plant Analysis</h2>
            <p>
              Enter a plant identifier with at least
              four recorded observations.
            </p>
          </div>
        </div>

        <form
          className="fp-search-form"
          onSubmit={predictFuture}
        >
          <div className="fp-search-field">
            <label htmlFor="fp-plant-id">
              Plant Identifier
            </label>

            <input
              id="fp-plant-id"
              type="text"
              placeholder="e.g. PLANT-001"
              value={plantId}
              onChange={(event) => {
                setPlantId(event.target.value);
                setPrediction(null);
                setError("");
              }}
              disabled={loading}
            />
          </div>

          <button
            type="submit"
            className="fp-predict-button"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="fp-spinner" />
                Analyzing...
              </>
            ) : (
              <>
                <span>✦</span>
                Predict Future
                <span>↗</span>
              </>
            )}
          </button>
        </form>

        <div className="fp-search-footnote">
          <span>◈ LSTM Development Model</span>
          <span>◷ Four-Observation Sequence</span>
        </div>
      </section>

      {/* ERROR */}
      {error && (
        <div className="fp-error" role="alert">
          <div className="fp-error-icon">!</div>

          <div>
            <strong>Prediction Unavailable</strong>
            <p>{error}</p>
          </div>
        </div>
      )}

      {/* LOADING */}
      {loading && (
        <div className="fp-loading" role="status">
          <span className="fp-spinner" />
          Processing historical observations...
        </div>
      )}

      {/* RESULTS */}
      {prediction && !loading && (
        <div className="fp-results">
          {/* SUMMARY */}
          <div className="fp-summary-grid">
            {summaryCards.map((card) => (
              <article
                className="fp-summary-card"
                key={card.label}
              >
                <div className="fp-summary-icon">
                  {card.icon}
                </div>

                <span>{card.label}</span>
                <strong>{card.value}</strong>
                <small>{card.detail}</small>
              </article>
            ))}
          </div>

          {/* MAIN PREDICTION */}
          <section className="fp-main-result">
            <div className="fp-main-result-top">
              <div>
                <span className="fp-eyebrow">
                  EXPERIMENTAL MODEL OUTPUT
                </span>
                <h2>Predicted Next Condition</h2>
              </div>

              <span className="fp-experimental-badge">
                ◈ Development Model
              </span>
            </div>

            <div className="fp-result-condition">
              <div className="fp-result-symbol">
                {isHealthy ? "🌿" : "🔬"}
              </div>

              <div>
                <span>ESTIMATED NEXT STATE</span>

                <h3>{nextCondition}</h3>

                <p>
                  Generated from the recent recorded
                  observation sequence.
                </p>
              </div>
            </div>

            <div className="fp-score-panel">
              <div className="fp-score-heading">
                <div>
                  <h3>Diseased-Class Model Score</h3>
                  <p>
                    LSTM output score for the Diseased
                    class.
                  </p>
                </div>

                <strong>
                  {score !== null
                    ? `${score.toFixed(2)}%`
                    : "N/A"}
                </strong>
              </div>

              <div
                className="fp-score-track"
                role="progressbar"
                aria-label="Diseased-class model score"
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={score ?? 0}
              >
                <div
                  className="fp-score-fill"
                  style={{
                    width: `${score ?? 0}%`,
                  }}
                />
              </div>

              <p className="fp-score-disclaimer">
                This score is not prediction accuracy,
                validated disease risk, or biological
                health percentage.
              </p>
            </div>
          </section>

          {/* TEMPORAL SEQUENCE */}
          <section className="fp-sequence-card">
            <div className="fp-section-title">
              <span className="fp-eyebrow">
                SEQUENTIAL MODEL INPUT
              </span>

              <h2>Recent Health Sequence</h2>

              <p>
                Chronological observations used by
                the temporal model.
              </p>
            </div>

            <div className="fp-sequence-flow">
              {historyUsed.map((item, index) => {
                const healthy =
                  String(item.health_state || "")
                    .toLowerCase() === "healthy";

                return (
                  <div
                    className="fp-sequence-step"
                    key={index}
                  >
                    <div className="fp-step-number">
                      t{index + 1}
                    </div>

                    <div className="fp-step-icon">
                      {healthy ? "🌿" : "🔬"}
                    </div>

                    <strong>
                      {formatCondition(
                        item.health_state
                      )}
                    </strong>

                    <small>
                      Observation {index + 1}
                    </small>
                  </div>
                );
              })}
            </div>

            <div className="fp-sequence-connector">
              <span>↓</span>
            </div>

            <div className="fp-lstm-block">
              <span>🧠</span>

              <div>
                <strong>LSTM Development Model</strong>
                <small>
                  Temporal feature processing
                </small>
              </div>
            </div>

            <div className="fp-sequence-connector">
              <span>↓</span>
            </div>

            <div className="fp-next-state">
              <span>PREDICTED NEXT STATE · t+1</span>
              <strong>{nextCondition}</strong>
              <small>
                Experimental output, not a
                validated clinical or agricultural
                forecast
              </small>
            </div>
          </section>

          {/* OBSERVATION HISTORY */}
          <section className="fp-history-card">
            <div className="fp-section-title">
              <span className="fp-eyebrow">
                TEMPORAL INPUT DATA
              </span>

              <h2>Observations Used</h2>

              <p>
                The recorded assessments provided
                as input to the model.
              </p>
            </div>

            <div className="fp-history-list">
              {historyUsed.map((item, index) => {
                const healthy =
                  String(item.health_state || "")
                    .toLowerCase() === "healthy";

                const confidence = Number(
                  item.confidence
                );

                return (
                  <article
                    className="fp-history-item"
                    key={`${item.timestamp}-${index}`}
                  >
                    <div className="fp-history-number">
                      {String(index + 1).padStart(2, "0")}
                    </div>

                    <div className="fp-history-info">
                      <strong>
                        Observation {index + 1}
                      </strong>

                      <p>
                        {formatCondition(
                          item.prediction
                        )}
                      </p>

                      <small>
                        ◷ {formatDate(item.timestamp)}
                      </small>
                    </div>

                    <div className="fp-history-meta">
                      <span
                        className={`fp-health-badge ${
                          healthy
                            ? "healthy"
                            : "diseased"
                        }`}
                      >
                        {formatCondition(
                          item.health_state
                        )}
                      </span>

                      <small>
                        Model confidence:{" "}
                        <strong>
                          {Number.isFinite(confidence)
                            ? `${confidence.toFixed(2)}%`
                            : "N/A"}
                        </strong>
                      </small>
                    </div>
                  </article>
                );
              })}
            </div>
          </section>

          {/* MODEL TRANSPARENCY */}
          <section className="fp-model-card">
            <div className="fp-section-title">
              <span className="fp-eyebrow">
                MODEL TRANSPARENCY
              </span>

              <h2>About the Temporal Model</h2>
            </div>

            <div className="fp-model-details">
              <div>
                <span>MODEL ARCHITECTURE</span>
                <strong>
                  {prediction.model_type || "LSTM"}
                </strong>
              </div>

              <div>
                <span>DEVELOPMENT STATUS</span>
                <strong>
                  Proof of Concept
                </strong>
              </div>
            </div>

            <div className="fp-warning">
              <div>⚠</div>

              <p>
                <strong>Scientific limitation:</strong>{" "}
                This LSTM model was trained using
                synthetic development sequences.
                It has not been independently validated
                on a sufficiently large real
                longitudinal plant dataset. Its output
                should be interpreted as an experimental
                demonstration rather than a reliable
                future disease forecast.
              </p>
            </div>
          </section>

          {/* METHODOLOGY */}
          <section className="fp-method-card">
            <div className="fp-section-title">
              <span className="fp-eyebrow">
                SYSTEM WORKFLOW
              </span>

              <h2>How Future Prediction Works</h2>

              <p>
                The processing stages behind
                the temporal prediction pipeline.
              </p>
            </div>

            <div className="fp-method-flow">
              {[
                "Plant History",
                "Latest 4 Observations",
                "Feature Encoding",
                "LSTM Model",
                "Next Health State",
              ].map((step, index) => (
                <div
                  className="fp-method-step"
                  key={step}
                >
                  <span>
                    {String(index + 1).padStart(2, "0")}
                  </span>
                  <strong>{step}</strong>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}

export default FuturePrediction;
