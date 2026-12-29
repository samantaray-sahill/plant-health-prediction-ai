from fastapi import FastAPI, File, UploadFile, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import engine, get_db
import models

import tensorflow as tf
import numpy as np
from PIL import Image

import json
import io
import sys
from pathlib import Path

# Ensure src can be imported
sys.path.append(str(Path(__file__).resolve().parent))
from src.gradcam import generate_gradcam_base64

# ==================================================
# APPLICATION
# ==================================================

app = FastAPI(
    title="Plant Health Prediction API",
    description="Deep Learning Based Plant Health Assessment",
    version="1.0.0"
)

# Create database tables automatically
models.Base.metadata.create_all(bind=engine)

# ==================================================
# CORS
# ==================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================================================
# PATHS
# ==================================================

MODEL_PATH = "model/plant_health_mobilenetv2.keras"
CLASS_PATH = "model/class_names.json"
IMG_SIZE = (224, 224)

# ==================================================
# LOAD MODEL
# ==================================================

print("Loading Plant Health Model...")
model = tf.keras.models.load_model(MODEL_PATH)
print("Model loaded successfully!")

# ==================================================
# LOAD CLASS NAMES
# ==================================================

with open(CLASS_PATH, "r") as file:
    class_names = json.load(file)

print(f"Loaded {len(class_names)} classes.")

# ==================================================
# HEALTH STATUS
# ==================================================

def get_health_status(predicted_class):
    if "healthy" in predicted_class.lower():
        return "Healthy"
    return "Disease Detected"

# ==================================================
# ROOT ENDPOINT
# ==================================================

@app.get("/")
def root():
    return {
        "message": "Plant Health Prediction API is running",
        "model": "MobileNetV2",
        "classes": len(class_names)
    }

# ==================================================
# PREDICTION ENDPOINT
# ==================================================

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    # ----------------------------------------------
    # Read uploaded image
    # ----------------------------------------------
    image_bytes = await file.read()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    # ----------------------------------------------
    # Resize & Preprocess for inference
    # ----------------------------------------------
    resized_img = image.resize(IMG_SIZE)
    image_array = np.array(resized_img, dtype=np.float32)
    image_array = np.expand_dims(image_array, axis=0)

    # ----------------------------------------------
    # Model prediction
    # ----------------------------------------------
    predictions = model.predict(image_array, verbose=0)
    predicted_index = int(np.argmax(predictions[0]))
    predicted_class = class_names[predicted_index]
    confidence = float(predictions[0][predicted_index]) * 100
    status = get_health_status(predicted_class)

    # ----------------------------------------------
    # Generate Grad-CAM Heatmap Overlay
    # ----------------------------------------------
    try:
        gradcam_image = generate_gradcam_base64(
            image_bytes=image_bytes,
            model=model,
            target_size=IMG_SIZE,
            pred_index=predicted_index
        )
    except Exception as e:
        print(f"Grad-CAM generation error: {e}")
        gradcam_image = None

    # ----------------------------------------------
    # Response
    # ----------------------------------------------
    return {
        "prediction": predicted_class,
        "status": status,
        "confidence": round(confidence, 2),
        "gradcam_image": gradcam_image
    }

# ==================================================
# PLANT OBSERVATIONS & HISTORY (SQLITE DATABASE)
# ==================================================

@app.post("/plants/{plant_id}/observations")
def add_observation(
    plant_id: str,
    species: str,
    prediction: str,
    confidence: float,
    status: str,
    db: Session = Depends(get_db)
):
    observation = models.PlantObservation(
        plant_id=plant_id,
        species=species,
        prediction=prediction,
        confidence=confidence,
        status=status
    )
    db.add(observation)
    db.commit()
    db.refresh(observation)

    return {
        "message": "Observation saved successfully",
        "observation": {
            "id": observation.id,
            "plant_id": observation.plant_id,
            "species": observation.species,
            "prediction": observation.prediction,
            "confidence": observation.confidence,
            "status": observation.status,
            "timestamp": observation.timestamp
        }
    }

@app.get("/plants/{plant_id}/history")
def get_plant_history(
    plant_id: str,
    db: Session = Depends(get_db)
):
    observations = (
        db.query(models.PlantObservation)
        .filter(models.PlantObservation.plant_id == plant_id)
        .order_by(models.PlantObservation.timestamp.asc())
        .all()
    )

    return {
        "plant_id": plant_id,
        "total_observations": len(observations),
        "history": [
            {
                "id": obs.id,
                "species": obs.species,
                "prediction": obs.prediction,
                "confidence": obs.confidence,
                "status": obs.status,
                "image_path": obs.image_path,
                "gradcam_path": obs.gradcam_path,
                "timestamp": obs.timestamp
            }
            for obs in observations
        ]
    }