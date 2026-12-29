from fastapi import FastAPI, File, UploadFile, Depends, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi import HTTPException
from temporal_predictor import (
    predict_future_condition,
    SEQUENCE_LENGTH
)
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

# Auto-create tables in SQLite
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
# PATHS & CONFIG
# ==================================================

MODEL_PATH = "model/plant_health_mobilenetv2.keras"
CLASS_PATH = "model/class_names.json"
IMG_SIZE = (224, 224)

# ==================================================
# LOAD MODEL & CLASSES
# ==================================================

print("Loading Plant Health Model...")
model = tf.keras.models.load_model(MODEL_PATH)
print("Model loaded successfully!")

with open(CLASS_PATH, "r") as file:
    class_names = json.load(file)

print(f"Loaded {len(class_names)} classes.")

# ==================================================
# HELPER FUNCTIONS
# ==================================================

def get_health_status(predicted_class: str) -> str:
    if "healthy" in predicted_class.lower():
        return "Healthy"
    return "Disease Detected"

def get_species(prediction: str) -> str:
    name = prediction.lower()
    if "tomato" in name:
        return "Tomato"
    elif "potato" in name:
        return "Potato"
    elif "pepper" in name:
        return "Pepper"
    return "Unknown"

# Step 1: Health State Helper
def get_health_state(prediction: str, status: str) -> str:
    prediction_lower = prediction.lower()
    status_lower = status.lower()
    if "healthy" in prediction_lower:
        return "Healthy"
    if "disease" in status_lower:
        return "Diseased"
    return "At Risk"

# Step 2: Health Trend Calculation
def calculate_health_trend(observations) -> str:
    if not observations:
        return "No Data"
    if len(observations) == 1:
        return "Insufficient Data"

    recent = observations[-3:]
    states = [get_health_state(obs.prediction, obs.status) for obs in recent]
    
    latest_state = states[-1]
    previous_state = states[-2]

    # Transitions
    if previous_state == "Healthy" and latest_state == "Diseased":
        return "Worsening"
    if previous_state == "Diseased" and latest_state == "Healthy":
        return "Improving"
    
    # State counts
    healthy_count = states.count("Healthy")
    diseased_count = states.count("Diseased")

    if healthy_count >= 2:
        return "Stable / Healthy"
    if diseased_count >= 2:
        return "Persistent Disease"
        
    return "Stable"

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
# AUTOMATED PREDICTION & HISTORY SAVING
# ==================================================

@app.post("/predict")
async def predict(
    plant_id: str = Form("PLANT-001"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    image_bytes = await file.read()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    resized_img = image.resize(IMG_SIZE)
    image_array = np.array(resized_img, dtype=np.float32)
    image_array = np.expand_dims(image_array, axis=0)

    predictions = model.predict(image_array, verbose=0)
    predicted_index = int(np.argmax(predictions[0]))
    predicted_class = class_names[predicted_index]
    confidence = float(predictions[0][predicted_index]) * 100
    status = get_health_status(predicted_class)
    species = get_species(predicted_class)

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

    observation = models.PlantObservation(
        plant_id=plant_id,
        species=species,
        prediction=predicted_class,
        confidence=round(confidence, 2),
        status=status,
        image_path=None,
        gradcam_path=None
    )
    db.add(observation)
    db.commit()
    db.refresh(observation)

    return {
        "observation_id": observation.id,
        "plant_id": plant_id,
        "species": species,
        "prediction": predicted_class,
        "status": status,
        "confidence": round(confidence, 2),
        "gradcam_image": gradcam_image,
        "timestamp": observation.timestamp
    }

# ==================================================
# MANUAL OBSERVATIONS & HISTORY RETRIEVAL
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
                "timestamp": obs.timestamp
            }
            for obs in observations
        ]
    }

# ==================================================
# STEP 3: PLANT PROFILE & HEALTH TREND ENDPOINT
# ==================================================

@app.get("/plants/{plant_id}/profile")
def get_plant_profile(
    plant_id: str,
    db: Session = Depends(get_db)
):
    observations = (
        db.query(models.PlantObservation)
        .filter(models.PlantObservation.plant_id == plant_id)
        .order_by(models.PlantObservation.timestamp.asc())
        .all()
    )

    if not observations:
        return {
            "plant_id": plant_id,
            "exists": False,
            "message": "No observations found"
        }

    latest = observations[-1]
    current_state = get_health_state(latest.prediction, latest.status)
    trend = calculate_health_trend(observations)

    return {
        "exists": True,
        "plant_id": plant_id,
        "species": latest.species,
        "total_observations": len(observations),
        "current_condition": latest.prediction,
        "current_status": current_state,
        "confidence": latest.confidence,
        "trend": trend,
        "last_checked": latest.timestamp
    }

@app.get(
    "/plants/{plant_id}/future-prediction"
)
def get_future_prediction(
    plant_id: str,
    db: Session = Depends(get_db)
):

    # ---------------------------------------------
    # GET PLANT HISTORY
    # ---------------------------------------------

    observations = (

        db.query(
            models.PlantObservation
        )

        .filter(
            models.PlantObservation.plant_id
            == plant_id
        )

        .order_by(
            models.PlantObservation.timestamp.asc()
        )

        .all()

    )


    # ---------------------------------------------
    # PLANT NOT FOUND
    # ---------------------------------------------

    if not observations:

        raise HTTPException(
            status_code=404,
            detail=(
                f"No observations found "
                f"for Plant ID: {plant_id}"
            )
        )


    # ---------------------------------------------
    # INSUFFICIENT HISTORY
    # ---------------------------------------------

    if len(observations) < SEQUENCE_LENGTH:

        current_count = len(
            observations
        )

        needed = (
            SEQUENCE_LENGTH
            - current_count
        )

        raise HTTPException(
            status_code=400,
            detail={
                "message":
                    "Insufficient plant history.",

                "plant_id":
                    plant_id,

                "required_observations":
                    SEQUENCE_LENGTH,

                "current_observations":
                    current_count,

                "additional_observations_needed":
                    needed
            }
        )


    # ---------------------------------------------
    # TEMPORAL PREDICTION
    # ---------------------------------------------

    try:

        result = (
            predict_future_condition(
                observations
            )
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                "Temporal prediction failed: "
                + str(error)
            )
        )


    # ---------------------------------------------
    # LATEST OBSERVATIONS
    # ---------------------------------------------

    recent = observations[
        -SEQUENCE_LENGTH:
    ]


    history_used = []


    for observation in recent:

        prediction_lower = (
            str(
                observation.prediction
            )
            .lower()
        )

        health_state = (
            "Healthy"
            if "healthy" in prediction_lower
            else "Diseased"
        )


        history_used.append({

            "timestamp":
                observation.timestamp,

            "prediction":
                observation.prediction,

            "confidence":
                float(
                    observation.confidence
                ),

            "health_state":
                health_state

        })


    # ---------------------------------------------
    # RESPONSE
    # ---------------------------------------------

    return {

        "plant_id":
            plant_id,

        "species":
            observations[-1].species,

        "total_observations":
            len(observations),

        "observations_used":
            result[
                "observations_used"
            ],

        "predicted_next_condition":
            result[
                "predicted_state"
            ],

        "diseased_class_score":
            round(
                result[
                    "diseased_class_score"
                ],
                4
            ),

        "model_type":
            "LSTM",

        "model_status":
            "development_proof_of_concept",

        "validated":
            False,

        "history_used":
            history_used,

        "note": (
            "Prediction generated by the "
            "synthetic-data development "
            "temporal model. It is not a "
            "validated biological forecast."
        )

    }