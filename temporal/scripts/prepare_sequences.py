from pathlib import Path

import numpy as np
import pandas as pd


# -----------------------------------------
# PATHS
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = (
    PROJECT_ROOT
    / "temporal"
    / "data"
    / "development_temporal_data.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "temporal"
    / "data"
    / "processed"
)


# Number of previous observations
# used to predict the next observation

SEQUENCE_LENGTH = 4


# -----------------------------------------
# ENCODING
# -----------------------------------------

HEALTH_ENCODING = {
    "Healthy": 0,
    "Diseased": 1
}


def main():

    print("\nTEMPORAL SEQUENCE GENERATOR")
    print("=" * 60)


    if not DATA_FILE.exists():

        print("\nERROR: Development dataset not found.")

        print(DATA_FILE)

        return


    df = pd.read_csv(DATA_FILE)


    print(
        f"\nTotal observations: {len(df)}"
    )

    print(
        f"Unique plants: "
        f"{df['plant_id'].nunique()}"
    )


    # -------------------------------------
    # VALIDATION
    # -------------------------------------

    required_columns = [
        "plant_id",
        "species",
        "observation_number",
        "health_state",
        "confidence"
    ]


    missing_columns = [

        column

        for column in required_columns

        if column not in df.columns

    ]


    if missing_columns:

        print(
            "\nERROR: Missing columns:"
        )

        print(missing_columns)

        return


    unknown_states = set(
        df["health_state"].unique()
    ) - set(
        HEALTH_ENCODING.keys()
    )


    if unknown_states:

        print(
            "\nERROR: Unknown health states:"
        )

        print(unknown_states)

        return


    # -------------------------------------
    # ENCODE
    # -------------------------------------

    df["health_encoded"] = (
        df["health_state"]
        .map(HEALTH_ENCODING)
    )


    df["confidence_normalized"] = (
        df["confidence"] / 100.0
    )


    # -------------------------------------
    # CREATE SEQUENCES
    # -------------------------------------

    X = []

    y = []

    metadata = []


    for plant_id, group in df.groupby(
        "plant_id"
    ):

        group = group.sort_values(
            "observation_number"
        ).reset_index(drop=True)


        if len(group) <= SEQUENCE_LENGTH:

            print(
                f"\nSkipping {plant_id}: "
                f"not enough observations."
            )

            continue


        features = group[
            [
                "health_encoded",
                "confidence_normalized"
            ]
        ].values


        targets = (
            group["health_encoded"]
            .values
        )


        # Sliding window

        for start in range(
            len(group) - SEQUENCE_LENGTH
        ):

            end = (
                start
                + SEQUENCE_LENGTH
            )


            sequence = features[
                start:end
            ]


            target = targets[end]


            X.append(sequence)

            y.append(target)


            metadata.append({

                "plant_id":
                    plant_id,

                "species":
                    group.iloc[end][
                        "species"
                    ],

                "start_observation":
                    int(
                        group.iloc[start][
                            "observation_number"
                        ]
                    ),

                "end_observation":
                    int(
                        group.iloc[end - 1][
                            "observation_number"
                        ]
                    ),

                "target_observation":
                    int(
                        group.iloc[end][
                            "observation_number"
                        ]
                    ),

                "target_state":
                    group.iloc[end][
                        "health_state"
                    ]

            })


    # -------------------------------------
    # CONVERT TO NUMPY
    # -------------------------------------

    X = np.array(
        X,
        dtype=np.float32
    )

    y = np.array(
        y,
        dtype=np.int32
    )


    print("\n" + "=" * 60)

    print("SEQUENCE SUMMARY")

    print("=" * 60)


    print(
        "\nSequence length:",
        SEQUENCE_LENGTH
    )


    print(
        "Features per observation:",
        2
    )


    print(
        "Total sequences:",
        len(X)
    )


    print(
        "\nX shape:",
        X.shape
    )


    print(
        "y shape:",
        y.shape
    )


    # -------------------------------------
    # TARGET DISTRIBUTION
    # -------------------------------------

    if len(y) > 0:

        unique, counts = (
            np.unique(
                y,
                return_counts=True
            )
        )


        print(
            "\nTarget distribution:"
        )


        for value, count in zip(
            unique,
            counts
        ):

            label = (
                "Healthy"
                if value == 0
                else "Diseased"
            )

            print(
                f"{label}: {count}"
            )


    # -------------------------------------
    # SAVE
    # -------------------------------------

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    np.save(
        OUTPUT_DIR / "X_sequences.npy",
        X
    )


    np.save(
        OUTPUT_DIR / "y_targets.npy",
        y
    )


    metadata_df = pd.DataFrame(
        metadata
    )


    metadata_df.to_csv(
        OUTPUT_DIR
        / "sequence_metadata.csv",
        index=False
    )


    print(
        "\nSaved:"
    )

    print(
        OUTPUT_DIR
        / "X_sequences.npy"
    )

    print(
        OUTPUT_DIR
        / "y_targets.npy"
    )

    print(
        OUTPUT_DIR
        / "sequence_metadata.csv"
    )


    # -------------------------------------
    # SHOW FIRST SAMPLE
    # -------------------------------------

    if len(X) > 0:

        print(
            "\nExample sequence:"
        )

        print(X[0])


        print(
            "\nExample target:"
        )

        print(
            "Healthy"
            if y[0] == 0
            else "Diseased"
        )


    print(
        "\nSequence generation "
        "completed successfully."
    )


if __name__ == "__main__":
    main()