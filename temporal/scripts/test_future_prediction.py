from pathlib import Path

import numpy as np
import tensorflow as tf


# -------------------------------------------------
# PATHS
# -------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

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

HEALTH_ENCODING = {
    "Healthy": 0,
    "Diseased": 1
}


# -------------------------------------------------
# ENCODE ONE OBSERVATION
# -------------------------------------------------

def encode_observation(
    health_state,
    confidence
):

    if health_state not in HEALTH_ENCODING:

        raise ValueError(
            f"Unknown health state: "
            f"{health_state}"
        )

    health_value = (
        HEALTH_ENCODING[
            health_state
        ]
    )

    confidence_value = (
        float(confidence)
        / 100.0
    )

    return [
        health_value,
        confidence_value
    ]


# -------------------------------------------------
# MAIN
# -------------------------------------------------

def main():

    print("\nFUTURE CONDITION PREDICTION TEST")
    print("=" * 60)

    print(
        "\nIMPORTANT:"
        "\nThis uses the synthetic-data "
        "development LSTM."
        "\nThe output is a proof-of-concept "
        "prediction only."
    )


    # ---------------------------------------------
    # CHECK MODEL
    # ---------------------------------------------

    if not MODEL_PATH.exists():

        print(
            "\nERROR: Temporal model not found."
        )

        print(
            "\nExpected location:"
        )

        print(MODEL_PATH)

        return


    print(
        "\nModel found:"
    )

    print(MODEL_PATH)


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
        "Model loaded successfully."
    )


    # ---------------------------------------------
    # TEST OBSERVATIONS
    # ---------------------------------------------
    #
    # These are DEVELOPMENT TEST values.
    #
    # Later these will come automatically
    # from SQLite PlantObservation history.
    # ---------------------------------------------

    observations = [

    {
        "health_state": "Healthy",
        "confidence": 80
    },

    {
        "health_state": "Healthy",
        "confidence": 85
    },

    {
        "health_state": "Healthy",
        "confidence": 90
    },

    {
        "health_state": "Healthy",
        "confidence": 94
    }

]


    # ---------------------------------------------
    # VALIDATE LENGTH
    # ---------------------------------------------

    if len(observations) != SEQUENCE_LENGTH:

        print(
            f"\nERROR: Exactly "
            f"{SEQUENCE_LENGTH} observations "
            f"are required."
        )

        return


    # ---------------------------------------------
    # DISPLAY INPUT
    # ---------------------------------------------

    print(
        "\nINPUT OBSERVATIONS"
    )

    print(
        "-" * 40
    )


    for index, observation in enumerate(
        observations,
        start=1
    ):

        print(
            f"Observation {index}: "
            f"{observation['health_state']} "
            f"({observation['confidence']}%)"
        )


    # ---------------------------------------------
    # ENCODE INPUT
    # ---------------------------------------------

    encoded_sequence = [

        encode_observation(
            observation["health_state"],
            observation["confidence"]
        )

        for observation in observations

    ]


    print(
        "\nENCODED SEQUENCE"
    )

    print(
        "-" * 40
    )

    print(
        np.array(
            encoded_sequence
        )
    )


    # ---------------------------------------------
    # CREATE LSTM INPUT
    # ---------------------------------------------

    X = np.array(
        [encoded_sequence],
        dtype=np.float32
    )


    print(
        "\nLSTM input shape:"
    )

    print(
        X.shape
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


    predicted_class = (
        1
        if probability >= 0.5
        else 0
    )


    predicted_state = (
        "Diseased"
        if predicted_class == 1
        else "Healthy"
    )


    # ---------------------------------------------
    # OUTPUT
    # ---------------------------------------------

    print(
        "\n" + "=" * 60
    )

    print(
        "PREDICTION RESULT"
    )

    print(
        "=" * 60
    )


    print(
        f"\nRaw sigmoid output: "
        f"{probability:.4f}"
    )


    print(
        f"\nPredicted next condition: "
        f"{predicted_state}"
    )


    print(
        f"\nDiseased-class score: "
        f"{probability * 100:.2f}%"
    )


    print(
        "\nNOTE:"
        "\nThis score is the output of the "
        "development temporal model."
        "\nIt must not be interpreted as "
        "validated disease probability."
    )


    print(
        "\nFuture prediction test "
        "completed successfully."
    )


if __name__ == "__main__":
    main()