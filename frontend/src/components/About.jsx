
import "./About.css";

const features = [
  {
    icon: "🔬",
    title: "Disease Classification",
    description:
      "MobileNetV2 analyzes leaf images to classify healthy and disease conditions across the selected plant classes.",
    tag: "Deep Learning",
  },
  {
    icon: "🎯",
    title: "Explainable AI",
    description:
      "Grad-CAM visualizations highlight image regions that influence the model's classification decision.",
    tag: "Grad-CAM",
  },
  {
    icon: "📊",
    title: "Plant Health Monitoring",
    description:
      "Persistent plant records allow users to review previous assessments and classification confidence over time.",
    tag: "Historical Analytics",
  },
  {
    icon: "🧠",
    title: "Future Condition Prediction",
    description:
      "An experimental LSTM processes sequences of recorded observations to demonstrate next-state prediction.",
    tag: "Development Model",
  },
];

const technologies = [
  {
    icon: "⚛",
    title: "React + Vite",
    category: "Frontend",
    description: "Interactive and responsive user interface.",
  },
  {
    icon: "🐍",
    title: "FastAPI",
    category: "Backend",
    description: "Python API for prediction and plant history.",
  },
  {
    icon: "🌿",
    title: "MobileNetV2",
    category: "Classification",
    description: "Transfer-learning image classifier.",
  },
  {
    icon: "🔎",
    title: "Grad-CAM",
    category: "Explainability",
    description: "Visual model-attribution heatmaps.",
  },
  {
    icon: "🧠",
    title: "LSTM",
    category: "Temporal Model",
    description: "Experimental sequential prediction.",
  },
  {
    icon: "🗄",
    title: "SQLite",
    category: "Database",
    description: "Persistent plant and assessment records.",
  },
];

const workflow = [
  {
    number: "01",
    icon: "📷",
    title: "Leaf Image Upload",
    description:
      "The user uploads a leaf image and optionally assigns a Plant ID.",
  },
  {
    number: "02",
    icon: "⚙",
    title: "Image Processing",
    description:
      "The FastAPI backend prepares the image for model inference.",
  },
  {
    number: "03",
    icon: "🌱",
    title: "Disease Classification",
    description:
      "MobileNetV2 predicts a selected plant condition and returns classification confidence.",
  },
  {
    number: "04",
    icon: "🎯",
    title: "Visual Explanation",
    description:
      "Grad-CAM produces an attribution heatmap for the classification.",
  },
  {
    number: "05",
    icon: "📊",
    title: "Plant History",
    description:
      "The assessment is stored and becomes available for historical monitoring.",
  },
  {
    number: "06",
    icon: "🧠",
    title: "Temporal Prediction",
    description:
      "The experimental LSTM uses recent stored observations to estimate the next recorded health state.",
  },
];

function About() {
  return (
    <div className="about-modern-page">
      {/* PAGE INTRODUCTION */}
      <div className="about-page-heading">
        <span className="about-eyebrow">
          PROJECT OVERVIEW
        </span>

        <h1>About PlantAI</h1>

        <p>
          Discover the technologies, architecture,
          and research approach behind our intelligent
          plant health assessment platform.
        </p>
      </div>

      {/* HERO */}
      <section className="about-hero">
        <div className="about-hero-content">
          <span className="about-hero-label">
            ✦ DEEP LEARNING FOR AGRICULTURE
          </span>

          <h2>
            Intelligent Plant Health
            <span> Assessment & Prediction</span>
          </h2>

          <p>
            PlantAI combines computer vision,
            explainable artificial intelligence,
            and historical monitoring to help
            users explore plant leaf conditions
            through an accessible web application.
          </p>

          <div className="about-hero-tags">
            <span>MobileNetV2</span>
            <span>Grad-CAM</span>
            <span>LSTM</span>
            <span>FastAPI</span>
          </div>
        </div>

        <div className="about-hero-decoration">
          <div className="about-orbit about-orbit-one" />
          <div className="about-orbit about-orbit-two" />
          <div className="about-hero-plant">🌿</div>
        </div>
      </section>

      {/* DATASET */}
      <section className="about-section">
        <div className="about-section-heading">
          <div>
            <span className="about-eyebrow">
              TRAINING DATA
            </span>
            <h2>Dataset Overview</h2>
            <p>
              The selected PlantVillage subset used
              for leaf-image classification.
            </p>
          </div>
        </div>

        <div className="about-dataset-grid">
          <article className="about-dataset-card">
            <div className="about-dataset-icon">🖼</div>
            <strong>20,654</strong>
            <span>Leaf Images</span>
            <small>Selected PlantVillage subset</small>
          </article>

          <article className="about-dataset-card">
            <div className="about-dataset-icon">📚</div>
            <strong>15</strong>
            <span>Classification Classes</span>
            <small>Healthy and disease categories</small>
          </article>

          <article className="about-dataset-card">
            <div className="about-dataset-icon">🌱</div>
            <strong>3</strong>
            <span>Crop Types</span>
            <small>Tomato, potato and bell pepper</small>
          </article>
        </div>

        <div className="about-dataset-note">
          <span>ⓘ</span>
          <p>
            PlantVillage contains curated leaf images.
            Performance on this dataset does not by
            itself establish accuracy under real-world
            field conditions.
          </p>
        </div>
      </section>

      {/* FEATURES */}
      <section className="about-section">
        <div className="about-section-heading">
          <div>
            <span className="about-eyebrow">
              CORE CAPABILITIES
            </span>
            <h2>What PlantAI Can Do</h2>
            <p>
              Four connected capabilities power the
              application.
            </p>
          </div>
        </div>

        <div className="about-feature-grid">
          {features.map((feature) => (
            <article
              className="about-feature-card"
              key={feature.title}
            >
              <div className="about-feature-icon">
                {feature.icon}
              </div>

              <span className="about-feature-tag">
                {feature.tag}
              </span>

              <h3>{feature.title}</h3>

              <p>{feature.description}</p>
            </article>
          ))}
        </div>
      </section>

      {/* SYSTEM ARCHITECTURE */}
      <section className="about-section">
        <div className="about-section-heading">
          <div>
            <span className="about-eyebrow">
              SYSTEM DESIGN
            </span>
            <h2>How the System Works</h2>
            <p>
              From leaf image analysis to historical
              monitoring and experimental forecasting.
            </p>
          </div>
        </div>

        <div className="about-architecture">
          <div className="about-architecture-step">
            <span className="about-architecture-icon">
              📷
            </span>
            <div>
              <small>INPUT LAYER</small>
              <strong>Leaf Image + Plant ID</strong>
              <p>React frontend</p>
            </div>
          </div>

          <div className="about-architecture-arrow">
            ↓
          </div>

          <div className="about-architecture-step">
            <span className="about-architecture-icon">
              ⚙
            </span>
            <div>
              <small>PROCESSING LAYER</small>
              <strong>FastAPI Backend</strong>
              <p>Preprocessing and inference</p>
            </div>
          </div>

          <div className="about-architecture-arrow">
            ↓
          </div>

          <div className="about-architecture-branches">
            <div className="about-architecture-step">
              <span className="about-architecture-icon">
                🌿
              </span>
              <div>
                <small>CLASSIFICATION</small>
                <strong>MobileNetV2</strong>
                <p>Predicted plant condition</p>
              </div>
            </div>

            <div className="about-architecture-step">
              <span className="about-architecture-icon">
                🎯
              </span>
              <div>
                <small>EXPLAINABILITY</small>
                <strong>Grad-CAM</strong>
                <p>Visual attribution map</p>
              </div>
            </div>
          </div>

          <div className="about-architecture-arrow">
            ↓
          </div>

          <div className="about-architecture-step">
            <span className="about-architecture-icon">
              🗄
            </span>
            <div>
              <small>STORAGE LAYER</small>
              <strong>SQLite Plant Records</strong>
              <p>Saved assessments and observation history</p>
            </div>
          </div>

          <div className="about-architecture-arrow">
            ↓
          </div>

          <div className="about-architecture-branches">
            <div className="about-architecture-step">
              <span className="about-architecture-icon">
                📈
              </span>
              <div>
                <small>MONITORING</small>
                <strong>Plant History</strong>
                <p>Observations and confidence trends</p>
              </div>
            </div>

            <div className="about-architecture-step">
              <span className="about-architecture-icon">
                🧠
              </span>
              <div>
                <small>EXPERIMENTAL</small>
                <strong>LSTM Next-State Model</strong>
                <p>Four-observation temporal input</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* WORKFLOW */}
      <section className="about-section">
        <div className="about-section-heading">
          <div>
            <span className="about-eyebrow">
              END-TO-END PIPELINE
            </span>
            <h2>Application Workflow</h2>
            <p>
              Six stages connect the frontend,
              backend, and AI components.
            </p>
          </div>
        </div>

        <div className="about-workflow-grid">
          {workflow.map((step) => (
            <article
              className="about-workflow-card"
              key={step.number}
            >
              <div className="about-workflow-top">
                <span>{step.number}</span>
                <div>{step.icon}</div>
              </div>

              <h3>{step.title}</h3>
              <p>{step.description}</p>
            </article>
          ))}
        </div>
      </section>

      {/* TECHNOLOGIES */}
      <section className="about-section">
        <div className="about-section-heading">
          <div>
            <span className="about-eyebrow">
              TECHNOLOGY STACK
            </span>
            <h2>Built With Modern Technologies</h2>
            <p>
              The tools and frameworks used across
              the application.
            </p>
          </div>
        </div>

        <div className="about-tech-grid">
          {technologies.map((tech) => (
            <article
              className="about-tech-card"
              key={tech.title}
            >
              <div className="about-tech-icon">
                {tech.icon}
              </div>

              <div>
                <span>{tech.category}</span>
                <h3>{tech.title}</h3>
                <p>{tech.description}</p>
              </div>
            </article>
          ))}
        </div>
      </section>

      {/* RESEARCH LIMITATIONS */}
      <section className="about-limitations">
        <div className="about-limitations-icon">
          ⚠
        </div>

        <div>
          <span className="about-eyebrow">
            RESEARCH TRANSPARENCY
          </span>

          <h2>Scientific Limitations</h2>

          <p>
            PlantAI is an academic prototype.
            Classification confidence indicates
            the model's certainty about its selected
            image class; it is not a measurement of
            biological plant health.
          </p>

          <p>
            Grad-CAM identifies influential image
            regions but does not establish biological
            causation.
          </p>

          <p>
            The LSTM temporal model was trained
            using synthetic development sequences
            and has not yet been independently
            validated on a sufficiently large
            longitudinal plant dataset. Its next-state
            outputs are experimental, not reliable
            real-world disease forecasts.
          </p>
        </div>
      </section>

      {/* FUTURE ENHANCEMENTS */}
      <section className="about-section">
        <div className="about-section-heading">
          <div>
            <span className="about-eyebrow">
              FUTURE RESEARCH
            </span>
            <h2>Future Enhancements</h2>
            <p>
              Potential directions for extending
              and validating the prototype.
            </p>
          </div>
        </div>

        <div className="about-future-grid">
          <div className="about-future-item">
            <span>01</span>
            <div>
              <h3>Real Longitudinal Data</h3>
              <p>
                Collect repeated observations of the
                same plants across time.
              </p>
            </div>
          </div>

          <div className="about-future-item">
            <span>02</span>
            <div>
              <h3>Field Validation</h3>
              <p>
                Evaluate image classification on
                photographs captured outside
                controlled datasets.
              </p>
            </div>
          </div>

          <div className="about-future-item">
            <span>03</span>
            <div>
              <h3>Temporal Model Evaluation</h3>
              <p>
                Validate future-condition prediction
                against genuine observed outcomes.
              </p>
            </div>
          </div>

          <div className="about-future-item">
            <span>04</span>
            <div>
              <h3>Expanded Crop Coverage</h3>
              <p>
                Add new crops and disease classes
                with suitable training data.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* FOOTER BANNER */}
      <section className="about-closing-banner">
        <span>🌿 PLANTAI</span>

        <h2>
          Exploring the Future of
          Intelligent Plant Monitoring
        </h2>

        <p>
          An academic deep-learning application
          combining computer vision, explainability,
          and experimental temporal modeling.
        </p>
      </section>
    </div>
  );
}

export default About;
