from pathlib import Path
import sqlite3

import numpy as np
import pandas as pd
import tensorflow as tf


# -------------------------------------------------
# PATHS
# -------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "backend"
    / "plant_health.db"
)

MODEL_PATH = (
    PROJECT_ROOT
    / "temporal"
    / "models"
    / "temporal_lstm_development.keras"
)


# -------------------------------------------------
# SETTINGS
# -------------------------------------------------

SEQUENCE_LENGTH = 4


# -------------------------------------------------
# CONVERT CURRENT CLASSIFICATION TO HEALTH STATE
# -------------------------------------------------

def get_health_state(prediction):

    prediction = str(prediction).lower()

    if "healthy" in prediction:
        return "Healthy"

    return "Diseased"


# -------------------------------------------------
# ENCODE ONE OBSERVATION
# -------------------------------------------------

def encode_observation(
    health_state,
    confidence
):

    health_encoded = (
        0
        if health_state == "Healthy"
        else 1
    )

    confidence_normalized = (
        float(confidence)
        / 100.0
    )

    return [
        health_encoded,
        confidence_normalized
    ]


# -------------------------------------------------
# LOAD PLANT HISTORY
# -------------------------------------------------

def load_plant_history(
    plant_id
):

    connection = sqlite3.connect(
        DATABASE_PATH
    )

    query = """
    SELECT
        id,
        plant_id,
        species,
        prediction,
        confidence,
        status,
        timestamp
    FROM plant_observations
    WHERE plant_id = ?
    ORDER BY timestamp ASC
    """

    df = pd.read_sql_query(
        query,
        connection,
        params=(plant_id,)
    )

    connection.close()

    return df


# -------------------------------------------------
# MAIN
# -------------------------------------------------

def main():

    print(
        "\nDATABASE → LSTM FUTURE PREDICTION"
    )

    print("=" * 60)


    print(
        "\nIMPORTANT:"
        "\nThe temporal LSTM currently uses "
        "synthetic development data."
        "\nIts prediction is proof-of-concept only."
    )


    # ---------------------------------------------
    # CHECK DATABASE
    # ---------------------------------------------

    if not DATABASE_PATH.exists():

        print(
            "\nERROR: Database not found."
        )

        print(DATABASE_PATH)

        return


    # ---------------------------------------------
    # CHECK MODEL
    # ---------------------------------------------

    if not MODEL_PATH.exists():

        print(
            "\nERROR: Temporal model not found."
        )

        print(MODEL_PATH)

        return


    # ---------------------------------------------
    # ASK FOR PLANT ID
    # ---------------------------------------------

    plant_id = input(
        "\nEnter Plant ID: "
    ).strip()


    if not plant_id:

        print(
            "\nERROR: Plant ID cannot be empty."
        )

        return


    # ---------------------------------------------
    # LOAD HISTORY
    # ---------------------------------------------

    df = load_plant_history(
        plant_id
    )


    if len(df) == 0:

        print(
            f"\nNo observations found "
            f"for Plant ID: {plant_id}"
        )

        return


    print(
        f"\nPlant found: {plant_id}"
    )

    print(
        f"Total observations: {len(df)}"
    )


    # ---------------------------------------------
    # REQUIRE 4 OBSERVATIONS
    # ---------------------------------------------

    if len(df) < SEQUENCE_LENGTH:

        needed = (
            SEQUENCE_LENGTH
            - len(df)
        )

        print(
            "\nINSUFFICIENT HISTORY"
        )

        print(
            f"\nAt least "
            f"{SEQUENCE_LENGTH} observations "
            f"are required."
        )

        print(
            f"Current observations: "
            f"{len(df)}"
        )

        print(
            f"Additional observations needed: "
            f"{needed}"
        )

        return


    # ---------------------------------------------
    # GET LATEST 4
    # ---------------------------------------------

    recent = (
        df.tail(
            SEQUENCE_LENGTH
        )
        .copy()
    )


    recent["health_state"] = (
        recent["prediction"]
        .apply(get_health_state)
    )


    print(
        "\nLATEST OBSERVATIONS USED"
    )

    print("-" * 60)


    for number, (_, row) in enumerate(
        recent.iterrows(),
        start=1
    ):

        print(
            f"\nTime Step {number}"
        )

        print(
            f"Prediction: "
            f"{row['prediction']}"
        )

        print(
            f"Health state: "
            f"{row['health_state']}"
        )

        print(
            f"Confidence: "
            f"{row['confidence']}%"
        )

        print(
            f"Timestamp: "
            f"{row['timestamp']}"
        )


    # ---------------------------------------------
    # ENCODE
    # ---------------------------------------------

    encoded_sequence = []


    for _, row in recent.iterrows():

        encoded = encode_observation(

            row["health_state"],

            row["confidence"]

        )

        encoded_sequence.append(
            encoded
        )


    print(
        "\nENCODED TEMPORAL SEQUENCE"
    )

    print("-" * 60)

    print(
        np.array(
            encoded_sequence
        )
    )


    # ---------------------------------------------
    # LSTM INPUT
    # ---------------------------------------------

    X = np.array(
        [encoded_sequence],
        dtype=np.float32
    )


    print(
        "\nLSTM input shape:",
        X.shape
    )


    # ---------------------------------------------
    # LOAD MODEL
    # ---------------------------------------------

    print(
        "\nLoading temporal model..."
    )


    model = tf.keras.models.load_model(
        MODEL_PATH
    )


    print(
        "Temporal model loaded successfully."
    )


    # ---------------------------------------------
    # PREDICT
    # ---------------------------------------------

    probability = float(

        model.predict(
            X,
            verbose=0
        )[0][0]

    )


    if probability >= 0.5:

        predicted_state = (
            "Diseased"
        )

    else:

        predicted_state = (
            "Healthy"
        )


    # ---------------------------------------------
    # RESULT
    # ---------------------------------------------

    print(
        "\n" + "=" * 60
    )

    print(
        "FUTURE CONDITION RESULT"
    )

    print(
        "=" * 60
    )


    print(
        f"\nPlant ID: "
        f"{plant_id}"
    )


    print(
        f"Observations used: "
        f"{SEQUENCE_LENGTH}"
    )


    print(
        f"Predicted next condition: "
        f"{predicted_state}"
    )


    print(
        f"Diseased-class score: "
        f"{probability * 100:.2f}%"
    )


    print(
        "\nNOTE:"
        "\nThis result comes from the "
        "synthetic-data development LSTM."
        "\nIt is not yet a validated "
        "biological disease forecast."
    )


    print(
        "\nDatabase future prediction "
        "completed successfully."
    )


if __name__ == "__main__":
    main()