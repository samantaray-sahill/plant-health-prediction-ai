import "./Dashboard.css";

const statistics = [
  {
    icon: "🧠",
    label: "AI Architecture",
    value: "MobileNetV2",
    detail: "Transfer learning",
  },
  {
    icon: "🍃",
    label: "Dataset Images",
    value: "20,654",
    detail: "PlantVillage dataset",
  },
  {
    icon: "🔬",
    label: "Detection Classes",
    value: "15",
    detail: "Healthy & disease classes",
  },
  {
    icon: "✨",
    label: "Explainability",
    value: "Grad-CAM",
    detail: "Visual model insights",
  },
];

const capabilities = [
  {
    icon: "🔎",
    title: "Disease Detection",
    description: "Identify supported plant leaf conditions using a trained deep learning model.",
    className: "capability-green",
  },
  {
    icon: "🧬",
    title: "Explainable AI",
    description: "Explore image regions that influence the model's classification.",
    className: "capability-purple",
  },
  {
    icon: "📊",
    title: "Health Monitoring",
    description: "Track plant observations, classification confidence and recorded trends.",
    className: "capability-blue",
  },
  {
    icon: "🔮",
    title: "Future Prediction",
    description: "Explore next-condition estimates from the LSTM development model.",
    className: "capability-orange",
  },
];

function Dashboard({ onAnalyze, onHistory }) {
  return (
    <div className="dashboard-page">
      <div className="dashboard-heading">
        <div>
          <span className="dashboard-eyebrow">✦ INTELLIGENT PLANT MONITORING</span>
          <h1>Welcome to PlantAI</h1>
          <p>
            Your workspace for AI-powered plant health assessment, explainability and monitoring.
          </p>
        </div>
        <span className="dashboard-version">🌱 PlantAI 2.0</span>
      </div>

      <section className="dashboard-hero">
        <div className="dashboard-hero-content">
          <span className="hero-label">🌿 AI-POWERED PLANT INTELLIGENCE</span>
          <h2>
            Healthier plants. <br />
            <span>Smarter insights.</span>
          </h2>
          <p>
            Analyze plant leaves with deep learning, visualize influential image regions and
            monitor observations over time.
          </p>
          <div className="dashboard-hero-actions">
            <button className="hero-primary-button" onClick={onAnalyze}>
              Analyze a Plant <span>↗</span>
            </button>
            <button className="hero-secondary-button" onClick={onHistory}>
              View History →
            </button>
          </div>
        </div>

        <div className="dashboard-hero-visual" aria-hidden="true">
          <div className="hero-orbit hero-orbit-one" />
          <div className="hero-orbit hero-orbit-two" />
          <div className="hero-plant-symbol">🌱</div>
          <div className="hero-floating-card hero-floating-top">
            <span>✦</span> AI Analysis
          </div>
          <div className="hero-floating-card hero-floating-bottom">
            <span>✓</span> Plant Monitoring
          </div>
        </div>
      </section>

      <div className="dashboard-section-heading">
        <div>
          <span className="dashboard-eyebrow">PLATFORM OVERVIEW</span>
          <h2>Built for intelligent analysis</h2>
        </div>
      </div>

      <div className="dashboard-stats-grid">
        {statistics.map((stat) => (
          <article className="dashboard-stat" key={stat.label}>
            <div className="dashboard-stat-icon">{stat.icon}</div>
            <span className="dashboard-stat-label">{stat.label}</span>
            <strong>{stat.value}</strong>
            <small>{stat.detail}</small>
          </article>
        ))}
      </div>

      <div className="dashboard-section-heading">
        <div>
          <span className="dashboard-eyebrow">POWERFUL FEATURES</span>
          <h2>Explore what PlantAI can do</h2>
          <p>
            A connected platform for leaf classification, monitoring and experimental forecasting.
          </p>
        </div>
      </div>

      <div className="dashboard-capabilities">
        {capabilities.map((feature) => (
          <article className={`dashboard-capability ${feature.className}`} key={feature.title}>
            <div className="capability-icon">{feature.icon}</div>
            <h3>{feature.title}</h3>
            <p>{feature.description}</p>
          </article>
        ))}
      </div>

      <section className="dashboard-bottom-banner">
        <div>
          <span className="dashboard-eyebrow">GET STARTED</span>
          <h2>Ready to analyze your next leaf?</h2>
          <p>
            Upload an image to generate a plant condition assessment and Grad-CAM visualization.
          </p>
        </div>
        <button onClick={onAnalyze}>Start Analysis ↗</button>
      </section>
    </div>
  );
}

export default Dashboard;