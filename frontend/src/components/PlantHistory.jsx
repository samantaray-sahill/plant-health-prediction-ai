
import { useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import PlantProfile from "./PlantProfile";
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

function PlantHistory() {
  const [plantId, setPlantId] = useState("");
  const [history, setHistory] = useState([]);
  const [plantData, setPlantData] = useState(null);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [searchedId, setSearchedId] = useState("");

  const loadHistory = async (event) => {
    event?.preventDefault();

    const id = plantId.trim();

    if (!id) {
      setError("Please enter a Plant ID.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setSearchedId(id);

      setPlantData(null);
      setHistory([]);
      setProfile(null);

      const encodedId = encodeURIComponent(id);

      const historyResponse = await fetch(
        `http://127.0.0.1:8000/plants/${encodedId}/history`
      );

      if (!historyResponse.ok) {
        throw new Error(
          "Unable to load plant history. Please verify the Plant ID and backend."
        );
      }

      const historyData = await historyResponse.json();

      const profileResponse = await fetch(
        `http://127.0.0.1:8000/plants/${encodedId}/profile`
      );

      if (!profileResponse.ok) {
        throw new Error(
          "Unable to load plant profile."
        );
      }

      const profileData = await profileResponse.json();

      setPlantData(historyData);
      setHistory(historyData.history || []);
      setProfile(profileData);
    } catch (err) {
      console.error("History loading error:", err);

      setError(
        err.message || "Failed to load plant history."
      );

      setPlantData(null);
      setHistory([]);
      setProfile(null);
    } finally {
      setLoading(false);
    }
  };

  const chartData = history.map((item, index) => {
    const value = Number(item.confidence);

    return {
      observation: `Obs ${index + 1}`,
      confidence: Number.isFinite(value) ? value : null,
      condition: item.prediction,
    };
  });

  const reversedHistory = [...history].reverse();

  return (
    <div className="plant-history-page">
      <div className="history-page-heading">
        <span className="history-eyebrow">
          PLANT MONITORING WORKSPACE
        </span>

        <h1>Plant Health Monitoring</h1>

        <p>
          Explore historical assessments, classification
          confidence and recorded health trends.
        </p>
      </div>

      {/* SEARCH */}
      <section className="history-search-card">
        <div className="history-search-heading">
          <div className="history-search-icon">
            🔎
          </div>

          <div>
            <h2>Find Your Plant</h2>
            <p>
              Enter a previously recorded Plant ID
              to view its monitoring history.
            </p>
          </div>
        </div>

        <form
          className="history-search-form"
          onSubmit={loadHistory}
        >
          <div className="history-search-field">
            <label htmlFor="history-plant-id">
              Plant Identifier
            </label>

            <input
              id="history-plant-id"
              type="text"
              placeholder="e.g. PLANT-001"
              value={plantId}
              onChange={(event) =>
                setPlantId(event.target.value)
              }
              disabled={loading}
            />
          </div>

          <button
            type="submit"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="history-spinner" />
                Loading...
              </>
            ) : (
              <>
                View History
                <span>↗</span>
              </>
            )}
          </button>
        </form>
      </section>

      {error && (
        <div className="history-error" role="alert">
          ⚠ {error}
        </div>
      )}

      {loading && (
        <div
          className="history-loading"
          role="status"
        >
          <span className="history-spinner" />
          Loading plant monitoring data...
        </div>
      )}

      {/* EMPTY STATE */}
      {!loading &&
        searchedId &&
        !error &&
        (!profile ||
          !profile.exists ||
          history.length === 0) && (
          <div className="history-empty-state">
            <div>🌱</div>
            <h3>No Observations Found</h3>

            <p>
              No recorded assessments were found for
              <strong> {searchedId}</strong>.
            </p>

            <small>
              Analyze this plant first to begin
              collecting its observation history.
            </small>
          </div>
        )}

      {/* PROFILE AND ANALYTICS */}
      {!loading &&
        plantData &&
        profile?.exists &&
        history.length > 0 && (
          <>
            <PlantProfile profile={profile} />

            <section className="history-chart-card">
              <div className="history-section-header">
                <div>
                  <span className="history-eyebrow">
                    AI MODEL ANALYTICS
                  </span>

                  <h2>
                    Prediction Confidence History
                  </h2>

                  <p>
                    Classification confidence across
                    recorded assessments.
                  </p>
                </div>

                <span className="history-chart-badge">
                  ● Model Confidence
                </span>
              </div>

              <div className="history-chart-container">
                <ResponsiveContainer
                  width="100%"
                  height={310}
                >
                  <LineChart
                    data={chartData}
                    margin={{
                      top: 12,
                      right: 20,
                      left: -12,
                      bottom: 5,
                    }}
                  >
                    <CartesianGrid
                      stroke="#e6eee8"
                      strokeDasharray="4 4"
                      vertical={false}
                    />

                    <XAxis
                      dataKey="observation"
                      tick={{
                        fill: "#819588",
                        fontSize: 11,
                      }}
                      tickLine={false}
                      axisLine={false}
                    />

                    <YAxis
                      domain={[0, 100]}
                      tick={{
                        fill: "#819588",
                        fontSize: 11,
                      }}
                      tickLine={false}
                      axisLine={false}
                      tickFormatter={(value) =>
                        `${value}%`
                      }
                    />

                    <Tooltip
                      formatter={(value) => [
                        value == null
                          ? "N/A"
                          : `${Number(value).toFixed(2)}%`,
                        "Model Confidence",
                      ]}
                      contentStyle={{
                        borderRadius: "12px",
                        border: "1px solid #dce9df",
                        boxShadow:
                          "0 8px 24px rgba(0,0,0,0.06)",
                      }}
                    />

                    <Line
                      type="monotone"
                      dataKey="confidence"
                      stroke="#168052"
                      strokeWidth={3}
                      dot={{
                        r: 5,
                        fill: "#ffffff",
                        stroke: "#168052",
                        strokeWidth: 2,
                      }}
                      activeDot={{
                        r: 7,
                        fill: "#168052",
                      }}
                      connectNulls={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </div>

              <div className="history-chart-note">
                <span>ⓘ</span>
                <p>
                  This chart represents model
                  classification confidence, not
                  biological plant health percentage.
                  Confidence changes may reflect
                  differences between images.
                </p>
              </div>
            </section>

            {/* TIMELINE */}
            <section className="history-timeline-section">
              <div className="history-section-header">
                <div>
                  <span className="history-eyebrow">
                    ASSESSMENT RECORDS
                  </span>

                  <h2>Observation Timeline</h2>

                  <p>
                    Your latest assessments appear
                    first.
                  </p>
                </div>

                <span className="history-count-badge">
                  {history.length} Records
                </span>
              </div>

              <div className="history-timeline">
                {reversedHistory.map((item, index) => {
                  const status = String(
                    item.status || "Unknown"
                  );

                  const isHealthy = status
                    .toLowerCase()
                    .includes("healthy");

                  const confidence = Number(
                    item.confidence
                  );

                  return (
                    <article
                      className="history-timeline-item"
                      key={item.id ?? index}
                    >
                      <div className="history-timeline-marker">
                        {isHealthy ? "✓" : "●"}
                      </div>

                      <div className="history-timeline-card">
                        <div className="history-timeline-top">
                          <div>
                            <span className="history-record-label">
                              ASSESSMENT #
                              {history.length - index}
                            </span>

                            <h3>
                              {formatCondition(
                                item.prediction
                              )}
                            </h3>
                          </div>

                          <span
                            className={`history-status-badge ${
                              isHealthy
                                ? "healthy"
                                : "diseased"
                            }`}
                          >
                            {status}
                          </span>
                        </div>

                        <div className="history-timeline-details">
                          <div>
                            <span>◷ Assessment Date</span>
                            <strong>
                              {formatDate(item.timestamp)}
                            </strong>
                          </div>

                          <div>
                            <span>◎ Model Confidence</span>
                            <strong>
                              {Number.isFinite(confidence)
                                ? `${confidence.toFixed(2)}%`
                                : "N/A"}
                            </strong>
                          </div>
                        </div>
                      </div>
                    </article>
                  );
                })}
              </div>
            </section>
          </>
        )}
    </div>
  );
}

export default PlantHistory;
