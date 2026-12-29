from pathlib import Path
import sqlite3

import pandas as pd


# -------------------------------------------------
# PATHS
# -------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "backend"
    / "plant_health.db"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "temporal"
    / "data"
    / "real"
)

OUTPUT_PATH = (
    OUTPUT_DIR
    / "real_temporal_observations.csv"
)


# -------------------------------------------------
# HEALTH STATE
# -------------------------------------------------

def get_health_state(prediction):

    prediction = str(prediction).lower()

    if "healthy" in prediction:
        return "Healthy"

    return "Diseased"


# -------------------------------------------------
# MAIN
# -------------------------------------------------

def main():

    print(
        "\nREAL TEMPORAL DATA EXPORT"
    )

    print("=" * 60)


    if not DATABASE_PATH.exists():

        print(
            "\nERROR: Database not found:"
        )

        print(DATABASE_PATH)

        return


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
        image_path,
        timestamp
    FROM plant_observations
    ORDER BY plant_id, timestamp
    """


    df = pd.read_sql_query(
        query,
        connection
    )


    connection.close()


    if df.empty:

        print(
            "\nNo observations found."
        )

        return


    # ---------------------------------------------
    # ONLY REAL PLANTS
    # ---------------------------------------------

    real_df = df[
        df["plant_id"]
        .astype(str)
        .str.contains(
            "-REAL-",
            case=False,
            na=False
        )
    ].copy()


    if real_df.empty:

        print(
            "\nNo real temporal observations "
            "found yet."
        )

        print(
            "\nUse Plant IDs such as:"
        )

        print("TOM-REAL-001")
        print("POT-REAL-001")
        print("PEP-REAL-001")

        return


    # ---------------------------------------------
    # PREPARE DATA
    # ---------------------------------------------

    real_df["timestamp"] = (
        pd.to_datetime(
            real_df["timestamp"],
            errors="coerce"
        )
    )


    real_df = real_df.dropna(
        subset=["timestamp"]
    )


    real_df["health_state"] = (
        real_df["prediction"]
        .apply(get_health_state)
    )


    real_df = real_df.sort_values(
        [
            "plant_id",
            "timestamp"
        ]
    )


    real_df[
        "observation_number"
    ] = (

        real_df
        .groupby("plant_id")
        .cumcount()
        + 1

    )


    real_df[
        "collection_date"
    ] = (

        real_df["timestamp"]
        .dt.strftime(
            "%Y-%m-%d %H:%M:%S"
        )

    )


    real_df["notes"] = ""


    # ---------------------------------------------
    # FINAL COLUMNS
    # ---------------------------------------------

    final_columns = [

        "plant_id",
        "species",
        "collection_date",
        "observation_number",
        "prediction",
        "health_state",
        "confidence",
        "image_path",
        "notes"

    ]


    real_df = real_df[
        final_columns
    ]


    # ---------------------------------------------
    # SAVE
    # ---------------------------------------------

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    real_df.to_csv(
        OUTPUT_PATH,
        index=False
    )


    # ---------------------------------------------
    # SUMMARY
    # ---------------------------------------------

    print(
        "\nEXPORT SUMMARY"
    )

    print("-" * 60)

    print(
        "Real observations:",
        len(real_df)
    )

    print(
        "Unique physical plants:",
        real_df["plant_id"].nunique()
    )


    print(
        "\nObservations per plant:"
    )

    print(
        real_df
        .groupby("plant_id")
        .size()
    )


    print(
        "\nHealth-state distribution:"
    )

    print(
        real_df[
            "health_state"
        ]
        .value_counts()
    )


    print(
        "\nSpecies distribution:"
    )

    print(
        real_df[
            "species"
        ]
        .value_counts()
    )


    print(
        "\nSaved to:"
    )

    print(
        OUTPUT_PATH
    )


    print(
        "\nReal temporal export "
        "completed successfully."
    )


if __name__ == "__main__":
    main()