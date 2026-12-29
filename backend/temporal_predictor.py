from pathlib import Path

import numpy as np
import tensorflow as tf


# -------------------------------------------------
# SETTINGS
# -------------------------------------------------

SEQUENCE_LENGTH = 4


# -------------------------------------------------
# MODEL PATH
# -------------------------------------------------

BACKEND_DIR = Path(__file__).resolve().parent

PROJECT_ROOT = BACKEND_DIR.parent

MODEL_PATH = (
    PROJECT_ROOT
    / "temporal"
    / "models"
    / "temporal_lstm_development.keras"
)


# -------------------------------------------------
# MODEL CACHE
# -------------------------------------------------

_temporal_model = None


# -------------------------------------------------
# HEALTH STATE
# -------------------------------------------------

def get_health_state(prediction: str):

    prediction = str(prediction).lower()

    if "healthy" in prediction:
        return "Healthy"

    return "Diseased"


# -------------------------------------------------
# LOAD MODEL
# -------------------------------------------------

def get_temporal_model():

    global _temporal_model

    if _temporal_model is None:

        if not MODEL_PATH.exists():

            raise FileNotFoundError(
                f"Temporal model not found: "
                f"{MODEL_PATH}"
            )

        print(
            "\nLoading temporal LSTM model..."
        )

        _temporal_model = (
            tf.keras.models.load_model(
                MODEL_PATH
            )
        )

        print(
            "Temporal LSTM loaded successfully."
        )

    return _temporal_model


# -------------------------------------------------
# ENCODE OBSERVATIONS
# -------------------------------------------------

def prepare_temporal_input(
    observations
):

    if len(observations) < SEQUENCE_LENGTH:

        raise ValueError(
            f"At least {SEQUENCE_LENGTH} "
            f"observations are required."
        )


    # We only use the latest 4 observations.

    recent = observations[
        -SEQUENCE_LENGTH:
    ]


    encoded_sequence = []


    for observation in recent:

        health_state = get_health_state(
            observation.prediction
        )


        health_encoded = (
            0
            if health_state == "Healthy"
            else 1
        )


        confidence_normalized = (
            float(observation.confidence)
            / 100.0
        )


        encoded_sequence.append(
            [
                health_encoded,
                confidence_normalized
            ]
        )


    X = np.array(
        [encoded_sequence],
        dtype=np.float32
    )


    return X, recent


# -------------------------------------------------
# PREDICT
# -------------------------------------------------

def predict_future_condition(
    observations
):

    X, recent = prepare_temporal_input(
        observations
    )


    model = get_temporal_model()


    probability = float(

        model.predict(
            X,
            verbose=0
        )[0][0]

    )


    predicted_state = (
        "Diseased"
        if probability >= 0.5
        else "Healthy"
    )


    return {
        "predicted_state":
            predicted_state,

        "diseased_class_score":
            probability,

        "observations_used":
            len(recent)
    }