
import { useEffect, useRef, useState } from "react";
import axios from "axios";
import "./AnalyzePlant.css";

function ImageUploader({ onResult, onImagePreview }) {
  const [plantId, setPlantId] = useState("PLANT-001");
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState("");

  const fileInputRef = useRef(null);
  const previewUrlRef = useRef(null);

  useEffect(() => {
    return () => {
      if (previewUrlRef.current) {
        URL.revokeObjectURL(previewUrlRef.current);
      }
    };
  }, []);

  const selectImage = (file) => {
    setError("");

    if (!file) return;

    const validTypes = [
      "image/jpeg",
      "image/png",
      "image/webp",
    ];

    if (!validTypes.includes(file.type)) {
      setError(
        "Please upload a JPG, PNG or WebP image."
      );
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("Image size must be below 10 MB.");
      return;
    }

    if (previewUrlRef.current) {
      URL.revokeObjectURL(previewUrlRef.current);
    }

    const url = URL.createObjectURL(file);

    previewUrlRef.current = url;

    setImage(file);
    setPreview(url);

    // Clear any result from the previous image.
    onResult?.(null);
    onImagePreview?.(url);
  };

  const handleImageChange = (event) => {
    selectImage(event.target.files?.[0]);
    event.target.value = "";
  };

  const handleDrop = (event) => {
    event.preventDefault();
    setDragActive(false);

    if (loading) return;

    selectImage(event.dataTransfer.files?.[0]);
  };

  const removeImage = () => {
    if (loading) return;

    if (previewUrlRef.current) {
      URL.revokeObjectURL(previewUrlRef.current);
      previewUrlRef.current = null;
    }

    setImage(null);
    setPreview(null);
    setError("");

    onResult?.(null);
    onImagePreview?.(null);
  };

  const analyzePlant = async () => {
    setError("");

    if (!plantId.trim()) {
      setError("Please enter a Plant ID.");
      return;
    }

    if (!image) {
      setError("Please select a leaf image.");
      return;
    }

    const formData = new FormData();

    formData.append("plant_id", plantId.trim());
    formData.append("file", image);

    try {
      setLoading(true);
      onResult?.(null);

      const response = await axios.post(
        "http://127.0.0.1:8000/predict",
        formData
      );

      onResult?.(response.data);
    } catch (err) {
      console.error("Prediction error:", err);

      setError(
        err.response?.data?.detail &&
        typeof err.response.data.detail === "string"
          ? err.response.data.detail
          : "Unable to analyze the image. Please check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="plant-upload-card">
      <div className="plant-upload-header">
        <div>
          <span className="plant-section-eyebrow">
            NEW ASSESSMENT
          </span>
          <h2>Analyze a Leaf</h2>
          <p>
            Provide a plant identifier and upload a clear
            leaf image to begin.
          </p>
        </div>

        <div className="plant-upload-header-icon">
          🌿
        </div>
      </div>

      {error && (
        <div className="plant-upload-error" role="alert">
          <span>⚠</span>
          <span>{error}</span>
        </div>
      )}

      <div className="plant-upload-field">
        <label htmlFor="plant-analysis-id">
          Plant Identifier
        </label>

        <input
          id="plant-analysis-id"
          type="text"
          placeholder="e.g. PLANT-001"
          value={plantId}
          onChange={(event) => {
            setPlantId(event.target.value);
            onResult?.(null);
          }}
          disabled={loading}
        />

        <small>
          Use the same ID for repeated observations
          of the same physical plant.
        </small>
      </div>

      <div className="plant-upload-field">
        <label>Leaf Image</label>

        <input
          ref={fileInputRef}
          type="file"
          accept=".jpg,.jpeg,.png,.webp"
          onChange={handleImageChange}
          disabled={loading}
          className="plant-file-input"
          aria-label="Choose leaf image"
        />

        <div
          className={`plant-dropzone ${
            dragActive ? "drag-active" : ""
          } ${preview ? "has-preview" : ""}`}
          onDragOver={(event) => {
            event.preventDefault();
            if (!loading) setDragActive(true);
          }}
          onDragLeave={(event) => {
            event.preventDefault();
            setDragActive(false);
          }}
          onDrop={handleDrop}
        >
          {preview ? (
            <div className="plant-image-preview">
              <img
                src={preview}
                alt="Selected leaf"
              />

              <div className="plant-preview-details">
                <strong>{image?.name}</strong>
                <span>
                  {image
                    ? (image.size / 1024 / 1024).toFixed(2)
                    : "0"}{" "}
                  MB
                </span>
              </div>

              <div className="plant-preview-actions">
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={loading}
                >
                  Change Image
                </button>

                <button
                  type="button"
                  className="plant-remove-image"
                  onClick={removeImage}
                  disabled={loading}
                >
                  Remove
                </button>
              </div>
            </div>
          ) : (
            <div className="plant-dropzone-empty">
              <div className="plant-dropzone-icon">
                ↑
              </div>

              <h3>Drop your leaf image here</h3>

              <p>
                Drag and drop an image or select one
                from your device.
              </p>

              <button
                type="button"
                onClick={() => fileInputRef.current?.click()}
                disabled={loading}
              >
                Browse Files
              </button>

              <small>
                JPG, PNG, WebP · Maximum 10 MB
              </small>
            </div>
          )}
        </div>
      </div>

      <button
        type="button"
        className="plant-analyze-button"
        onClick={analyzePlant}
        disabled={loading}
      >
        {loading ? (
          <>
            <span className="plant-loading-spinner" />
            Analyzing Leaf Image...
          </>
        ) : (
          <>
            <span>✦</span>
            Analyze Plant with AI
            <span>↗</span>
          </>
        )}
      </button>

      <div className="plant-upload-footer">
        <span>◈ MobileNetV2 Classification</span>
        <span>✦ Grad-CAM Explainability</span>
      </div>
    </section>
  );
}

export default ImageUploader;
