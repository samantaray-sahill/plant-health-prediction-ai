from pathlib import Path

import numpy as np
import pandas as pd
import tensorflow as tf

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import (
    Input,
    LSTM,
    Dense,
    Dropout
)
from tensorflow.keras.callbacks import EarlyStopping


# -------------------------------------------------
# PATHS
# -------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = (
    PROJECT_ROOT
    / "temporal"
    / "data"
    / "processed"
)

MODEL_DIR = (
    PROJECT_ROOT
    / "temporal"
    / "models"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "temporal"
    / "outputs"
)

X_PATH = (
    PROCESSED_DIR
    / "X_sequences.npy"
)

Y_PATH = (
    PROCESSED_DIR
    / "y_targets.npy"
)

MODEL_PATH = (
    MODEL_DIR
    / "temporal_lstm_development.keras"
)

HISTORY_PATH = (
    OUTPUT_DIR
    / "training_history.csv"
)


# -------------------------------------------------
# SETTINGS
# -------------------------------------------------

RANDOM_SEED = 42

EPOCHS = 50

BATCH_SIZE = 4


# -------------------------------------------------
# MAIN
# -------------------------------------------------

def main():

    print("\nTEMPORAL LSTM DEVELOPMENT TRAINING")
    print("=" * 60)

    print(
        "\nIMPORTANT:"
        "\nThis model uses synthetic development data."
        "\nIt is a proof-of-concept model only."
    )


    # ---------------------------------------------
    # REPRODUCIBILITY
    # ---------------------------------------------

    np.random.seed(
        RANDOM_SEED
    )

    tf.random.set_seed(
        RANDOM_SEED
    )


    # ---------------------------------------------
    # CHECK FILES
    # ---------------------------------------------

    if not X_PATH.exists():

        print(
            "\nERROR: X_sequences.npy not found."
        )

        print(X_PATH)

        return


    if not Y_PATH.exists():

        print(
            "\nERROR: y_targets.npy not found."
        )

        print(Y_PATH)

        return


    # ---------------------------------------------
    # LOAD DATA
    # ---------------------------------------------

    X = np.load(
        X_PATH
    )

    y = np.load(
        Y_PATH
    )


    print(
        "\nX shape:",
        X.shape
    )

    print(
        "y shape:",
        y.shape
    )


    if len(X) < 10:

        print(
            "\nERROR:"
            "\nToo few development sequences."
        )

        return


    # ---------------------------------------------
    # SHUFFLE INDICES
    # ---------------------------------------------

    indices = np.arange(
        len(X)
    )

    np.random.shuffle(
        indices
    )

    X = X[indices]

    y = y[indices]


    # ---------------------------------------------
    # DEVELOPMENT SPLIT
    # ---------------------------------------------

    total_samples = len(X)

    train_end = int(
        total_samples * 0.70
    )

    val_end = int(
        total_samples * 0.85
    )


    X_train = X[
        :train_end
    ]

    y_train = y[
        :train_end
    ]


    X_val = X[
        train_end:val_end
    ]

    y_val = y[
        train_end:val_end
    ]


    X_test = X[
        val_end:
    ]

    y_test = y[
        val_end:
    ]


    print("\nDEVELOPMENT SPLIT")
    print("-" * 40)

    print(
        "Training samples:",
        len(X_train)
    )

    print(
        "Validation samples:",
        len(X_val)
    )

    print(
        "Test samples:",
        len(X_test)
    )


    # ---------------------------------------------
    # MODEL
    # ---------------------------------------------

    sequence_length = (
        X.shape[1]
    )

    feature_count = (
        X.shape[2]
    )


    model = Sequential([

        Input(
            shape=(
                sequence_length,
                feature_count
            )
        ),

        LSTM(
            32,
            return_sequences=False
        ),

        Dropout(
            0.2
        ),

        Dense(
            16,
            activation="relu"
        ),

        Dense(
            1,
            activation="sigmoid"
        )

    ])


    # ---------------------------------------------
    # COMPILE
    # ---------------------------------------------

    model.compile(

        optimizer="adam",

        loss="binary_crossentropy",

        metrics=[
            "accuracy"
        ]

    )


    print("\nMODEL ARCHITECTURE")
    print("-" * 40)

    model.summary()


    # ---------------------------------------------
    # EARLY STOPPING
    # ---------------------------------------------

    early_stopping = EarlyStopping(

        monitor="val_loss",

        patience=8,

        restore_best_weights=True

    )


    # ---------------------------------------------
    # TRAIN
    # ---------------------------------------------

    print("\nTRAINING STARTED")
    print("-" * 40)


    history = model.fit(

        X_train,
        y_train,

        validation_data=(
            X_val,
            y_val
        ),

        epochs=EPOCHS,

        batch_size=BATCH_SIZE,

        callbacks=[
            early_stopping
        ],

        verbose=1

    )


    # ---------------------------------------------
    # TEST
    # ---------------------------------------------

    print("\nTEST EVALUATION")
    print("-" * 40)


    test_loss, test_accuracy = (
        model.evaluate(
            X_test,
            y_test,
            verbose=0
        )
    )


    print(
        f"Test loss: "
        f"{test_loss:.4f}"
    )

    print(
        f"Test accuracy: "
        f"{test_accuracy:.4f}"
    )


    # ---------------------------------------------
    # PREDICTIONS
    # ---------------------------------------------

    probabilities = (
        model.predict(
            X_test,
            verbose=0
        )
        .flatten()
    )


    predictions = (
        probabilities >= 0.5
    ).astype(int)


    print("\nTEST PREDICTIONS")
    print("-" * 40)


    for index in range(
        len(X_test)
    ):

        actual = (
            "Diseased"
            if y_test[index] == 1
            else "Healthy"
        )

        predicted = (
            "Diseased"
            if predictions[index] == 1
            else "Healthy"
        )


        print(
            f"Sample {index + 1}: "
            f"Actual={actual}, "
            f"Predicted={predicted}, "
            f"Probability="
            f"{probabilities[index]:.4f}"
        )


    # ---------------------------------------------
    # CREATE OUTPUT FOLDERS
    # ---------------------------------------------

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    # ---------------------------------------------
    # SAVE MODEL
    # ---------------------------------------------

    model.save(
        MODEL_PATH
    )


    # ---------------------------------------------
    # SAVE HISTORY
    # ---------------------------------------------

    history_df = pd.DataFrame(
        history.history
    )


    history_df.to_csv(
        HISTORY_PATH,
        index=False
    )


    print("\nFILES SAVED")
    print("-" * 40)

    print(
        "Model:"
    )

    print(
        MODEL_PATH
    )

    print(
        "\nTraining history:"
    )

    print(
        HISTORY_PATH
    )


    print(
        "\nDevelopment LSTM training "
        "completed successfully."
    )


if __name__ == "__main__":
    main()