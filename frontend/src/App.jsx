
import { useState } from "react";
import "./App.css";

import ImageUploader from "./components/ImageUploader";
import PredictionResult from "./components/PredictionResult";
import PlantHistory from "./components/PlantHistory";
import Dashboard from "./components/Dashboard";
import About from "./components/About";
import FuturePrediction from "./components/FuturePrediction";

const navigation = [
  { id: "home", label: "Dashboard", icon: "▦" },
  { id: "analyze", label: "Analyze Plant", icon: "◎" },
  { id: "history", label: "Plant History", icon: "◷" },
  { id: "future", label: "Future Prediction", icon: "◇" },
  { id: "about", label: "About Project", icon: "ⓘ" },
];

function App() {
  const [page, setPage] = useState("home");
  const [result, setResult] = useState(null);
  const [originalImage, setOriginalImage] = useState(null);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const currentPage =
    navigation.find((item) => item.id === page) ||
    navigation[0];

  const navigateTo = (nextPage) => {
    setPage(nextPage);
    setMobileMenuOpen(false);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <div className="app-shell">
      {mobileMenuOpen && (
        <button
          type="button"
          className="sidebar-overlay"
          aria-label="Close navigation"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      <aside
        className={`app-sidebar ${
          mobileMenuOpen ? "sidebar-open" : ""
        }`}
      >
        <div
          className="sidebar-brand"
          onClick={() => navigateTo("home")}
          role="button"
          tabIndex={0}
          onKeyDown={(event) => {
            if (event.key === "Enter") navigateTo("home");
          }}
        >
          <span className="brand-icon">🌿</span>
          <div>
            <strong>PlantAI</strong>
            <small>PLANT INTELLIGENCE</small>
          </div>
        </div>

        <div className="sidebar-section-label">
          WORKSPACE
        </div>

        <nav className="sidebar-navigation" aria-label="Main navigation">
          {navigation.map((item) => (
            <button
              type="button"
              key={item.id}
              className={`sidebar-link ${
                page === item.id ? "active" : ""
              }`}
              onClick={() => navigateTo(item.id)}
              aria-current={page === item.id ? "page" : undefined}
            >
              <span className="sidebar-link-icon">
                {item.icon}
              </span>
              <span>{item.label}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-info-card">
            <span>✦ AI-POWERED PLATFORM</span>
            <p>
              Intelligent plant health monitoring
              and disease analysis.
            </p>
          </div>

          <div className="sidebar-version">
            PlantAI · Version 2.0
          </div>
        </div>
      </aside>

      <div className="app-workspace">
        <header className="app-topbar">
          <div className="topbar-left">
            <button
              type="button"
              className="mobile-menu-button"
              onClick={() =>
                setMobileMenuOpen((open) => !open)
              }
              aria-label="Open navigation"
              aria-expanded={mobileMenuOpen}
            >
              ☰
            </button>

            <div className="topbar-page-info">
              <span className="topbar-eyebrow">
                PLANT HEALTH MONITORING
              </span>
              <h2>{currentPage.label}</h2>
            </div>
          </div>

          <div className="topbar-right">
            <span className="topbar-status">
              <span className="status-dot" />
              AI Workspace
            </span>
            <div className="topbar-avatar">🌱</div>
          </div>
        </header>

        <main className="app-main">
          {page === "home" && (
            <Dashboard
              onAnalyze={() => navigateTo("analyze")}
              onHistory={() => navigateTo("history")}
            />
          )}

          {page === "analyze" && (
            <div className="analyze-view">
              <div className="page-intro">
                <span className="page-eyebrow">
                  AI-POWERED DIAGNOSIS
                </span>
                <h1>Plant Health Assessment</h1>
                <p>
                  Upload a leaf image to evaluate its
                  condition, detect disease, and
                  explore Grad-CAM explainability maps.
                </p>
              </div>

              <ImageUploader
                onResult={setResult}
                onImagePreview={setOriginalImage}
              />

              <PredictionResult
                result={result}
                originalImage={originalImage}
              />
            </div>
          )}

          {page === "history" && (
            <div className="history-view">
              <PlantHistory />
            </div>
          )}

          {page === "future" && (
            <div className="future-view">
              <FuturePrediction />
            </div>
          )}

          {page === "about" && (
            <div className="about-view">
              <About />
            </div>
          )}
        </main>

        <footer className="app-footer">
          <span>
            © 2026 PlantAI · Plant Health Assessment
          </span>
          <span>
            MobileNetV2 · LSTM · Grad-CAM · FastAPI
          </span>
        </footer>
      </div>
    </div>
  );
}

export default App;
