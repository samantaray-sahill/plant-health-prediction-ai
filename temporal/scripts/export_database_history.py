from pathlib import Path
import sqlite3
import pandas as pd


# ----------------------------------------
# PATHS
# ----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "backend"
    / "plant_health.db"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "temporal"
    / "data"
    / "processed"
    / "database_temporal_observations.csv"
)


# ----------------------------------------
# HEALTH STATE
# ----------------------------------------

def get_health_state(prediction):

    prediction = str(prediction).lower()

    if "healthy" in prediction:
        return "Healthy"

    return "Diseased"


# ----------------------------------------
# MAIN
# ----------------------------------------

def main():

    print("\nPLANT DATABASE TEMPORAL EXPORT")
    print("=" * 55)


    # Check database

    if not DATABASE_PATH.exists():

        print("\nERROR: Database not found.")

        print("\nExpected location:")
        print(DATABASE_PATH)

        return


    print("\nDatabase found:")
    print(DATABASE_PATH)


    # Connect database

    connection = sqlite3.connect(
        DATABASE_PATH
    )


    # Find tables

    tables = pd.read_sql_query(
        """
        SELECT name
        FROM sqlite_master
        WHERE type='table';
        """,
        connection
    )


    print("\nDatabase tables:")

    for table in tables["name"]:

        print(" -", table)


    # Detect observation table

    possible_tables = [
        table
        for table in tables["name"]
        if "observation" in table.lower()
    ]


    if not possible_tables:

        print(
            "\nERROR: Could not find "
            "an observation table."
        )

        connection.close()

        return


    table_name = possible_tables[0]


    print(
        f"\nUsing observation table: "
        f"{table_name}"
    )


    # Read observations

    query = f"""
    SELECT *
    FROM {table_name}
    """


    df = pd.read_sql_query(
        query,
        connection
    )


    connection.close()


    print(
        f"\nTotal database observations: "
        f"{len(df)}"
    )


    if len(df) == 0:

        print(
            "\nThe database contains "
            "no observations."
        )

        return


    print("\nColumns found:")

    for column in df.columns:

        print(" -", column)


    # ----------------------------------------
    # VALIDATE IMPORTANT COLUMNS
    # ----------------------------------------

    required_columns = [
        "plant_id",
        "species",
        "prediction",
        "confidence",
        "timestamp"
    ]


    missing_columns = [

        column

        for column in required_columns

        if column not in df.columns

    ]


    if missing_columns:

        print("\nERROR:")

        print(
            "Required columns are missing:"
        )

        print(missing_columns)

        return


    # ----------------------------------------
    # CLEAN DATA
    # ----------------------------------------

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )


    df["confidence"] = pd.to_numeric(
        df["confidence"],
        errors="coerce"
    )


    df["health_state"] = (
        df["prediction"]
        .apply(get_health_state)
    )


    # Sort observations chronologically

    df = df.sort_values(
        by=[
            "plant_id",
            "timestamp"
        ]
    )


    # ----------------------------------------
    # OBSERVATION NUMBER
    # ----------------------------------------

    df["observation_number"] = (

        df.groupby("plant_id")
        .cumcount()
        + 1

    )


    # ----------------------------------------
    # TIME DIFFERENCE
    # ----------------------------------------

    df["hours_since_previous"] = (

        df.groupby("plant_id")[
            "timestamp"
        ]
        .diff()
        .dt.total_seconds()
        / 3600

    )


    # First observation has no previous one

    df["hours_since_previous"] = (
        df["hours_since_previous"]
        .fillna(0)
    )


    # ----------------------------------------
    # SAVE
    # ----------------------------------------

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )


    df.to_csv(
        OUTPUT_PATH,
        index=False
    )


    # ----------------------------------------
    # SUMMARY
    # ----------------------------------------

    print("\n" + "=" * 55)

    print("TEMPORAL DATA SUMMARY")

    print("=" * 55)


    print(
        "\nUnique Plant IDs:",
        df["plant_id"].nunique()
    )


    print(
        "\nSpecies:"
    )

    print(
        df["species"]
        .value_counts()
    )


    print(
        "\nHealth states:"
    )

    print(
        df["health_state"]
        .value_counts()
    )


    observations_per_plant = (

        df.groupby("plant_id")
        .size()
        .sort_values(
            ascending=False
        )

    )


    print(
        "\nObservations per plant:"
    )

    print(
        observations_per_plant
    )


    print(
        "\nPlants with at least "
        "2 observations:",
        (observations_per_plant >= 2)
        .sum()
    )


    print(
        "Plants with at least "
        "3 observations:",
        (observations_per_plant >= 3)
        .sum()
    )


    print(
        "Plants with at least "
        "4 observations:",
        (observations_per_plant >= 4)
        .sum()
    )


    print(
        "Plants with at least "
        "5 observations:",
        (observations_per_plant >= 5)
        .sum()
    )


    print("\nOutput saved to:")

    print(OUTPUT_PATH)


    print(
        "\nDatabase temporal export "
        "completed successfully."
    )


if __name__ == "__main__":
    main()