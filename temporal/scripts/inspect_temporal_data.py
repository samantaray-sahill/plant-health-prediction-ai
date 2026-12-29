import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = (
    BASE_DIR
    / "data"
    / "temporal_observations.csv"
)


def main():

    print("\nPLANT HEALTH TEMPORAL DATA INSPECTOR")
    print("=" * 45)

    if not DATA_FILE.exists():

        print("\nERROR:")
        print("Temporal dataset was not found.")

        print("\nExpected path:")
        print(DATA_FILE)

        return


    df = pd.read_csv(DATA_FILE)


    print("\nDataset loaded successfully.")

    print("\nNumber of observations:")
    print(len(df))


    print("\nColumns:")
    print(list(df.columns))


    print("\nNumber of plants:")
    print(df["plant_id"].nunique())


    print("\nSpecies:")
    print(df["species"].value_counts())


    print("\nObservations per plant:")

    observations_per_plant = (
        df.groupby("plant_id")
        .size()
    )

    print(observations_per_plant)


    print("\nChronological observations:")
    print("-" * 45)


    for plant_id, group in df.groupby("plant_id"):

        group = group.sort_values(
            "observation_number"
        )

        print(f"\nPlant: {plant_id}")

        for _, row in group.iterrows():

            print(
                f"Observation "
                f"{row['observation_number']}: "
                f"{row['prediction']} "
                f"({row['confidence']}%)"
            )


    print("\n" + "=" * 45)

    print(
        "Temporal dataset inspection completed."
    )


if __name__ == "__main__":
    main()