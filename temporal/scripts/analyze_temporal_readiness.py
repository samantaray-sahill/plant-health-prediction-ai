from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = (
    PROJECT_ROOT
    / "temporal"
    / "data"
    / "processed"
    / "database_temporal_observations.csv"
)


MIN_SEQUENCE_LENGTH = 4


def main():

    print("\nTEMPORAL DATA READINESS ANALYSIS")
    print("=" * 60)


    if not DATA_FILE.exists():

        print("\nERROR: Temporal CSV not found.")
        print(DATA_FILE)

        return


    df = pd.read_csv(DATA_FILE)


    print("\nDataset loaded successfully.")

    print(
        "\nTotal observations:",
        len(df)
    )

    print(
        "Unique plants:",
        df["plant_id"].nunique()
    )


    # -----------------------------------
    # HEALTH STATE DISTRIBUTION
    # -----------------------------------

    print("\nHEALTH STATE DISTRIBUTION")
    print("-" * 40)

    health_counts = (
        df["health_state"]
        .value_counts()
    )

    print(health_counts)


    # -----------------------------------
    # SPECIES DISTRIBUTION
    # -----------------------------------

    print("\nSPECIES DISTRIBUTION")
    print("-" * 40)

    print(
        df["species"]
        .value_counts()
    )


    # -----------------------------------
    # OBSERVATIONS PER PLANT
    # -----------------------------------

    observations_per_plant = (
        df.groupby("plant_id")
        .size()
        .sort_values(
            ascending=False
        )
    )


    print("\nOBSERVATIONS PER PLANT")
    print("-" * 40)

    print(observations_per_plant)


    # -----------------------------------
    # ELIGIBLE PLANTS
    # -----------------------------------

    eligible_plants = (
        observations_per_plant[
            observations_per_plant
            >= MIN_SEQUENCE_LENGTH
        ]
    )


    print(
        f"\nPlants with >= "
        f"{MIN_SEQUENCE_LENGTH} observations:"
    )

    print(eligible_plants)


    # -----------------------------------
    # TRANSITIONS
    # -----------------------------------

    print("\nOBSERVED STATE TRANSITIONS")
    print("-" * 40)


    transitions = {}


    for plant_id, group in df.groupby(
        "plant_id"
    ):

        group = group.sort_values(
            "timestamp"
        )

        states = (
            group["health_state"]
            .tolist()
        )


        for i in range(
            len(states) - 1
        ):

            transition = (
                states[i],
                states[i + 1]
            )

            transitions[transition] = (
                transitions.get(
                    transition,
                    0
                )
                + 1
            )


    if transitions:

        for transition, count in (
            transitions.items()
        ):

            print(
                f"{transition[0]}"
                f" -> "
                f"{transition[1]}"
                f": {count}"
            )

    else:

        print(
            "No transitions available."
        )


    # -----------------------------------
    # READINESS CHECK
    # -----------------------------------

    print("\n" + "=" * 60)

    print("MODEL READINESS")
    print("=" * 60)


    healthy_count = (
        health_counts.get(
            "Healthy",
            0
        )
    )

    diseased_count = (
        health_counts.get(
            "Diseased",
            0
        )
    )


    problems = []


    if len(df) < 50:

        problems.append(
            "Very few temporal observations."
        )


    if len(eligible_plants) < 5:

        problems.append(
            "Too few plants have usable sequences."
        )


    if healthy_count == 0:

        problems.append(
            "No Healthy observations."
        )


    if diseased_count == 0:

        problems.append(
            "No Diseased observations."
        )


    if problems:

        print(
            "\nDataset is NOT ready "
            "for reliable LSTM training."
        )

        print("\nReasons:")

        for problem in problems:

            print(
                " -",
                problem
            )

    else:

        print(
            "\nDataset has basic "
            "requirements for temporal modelling."
        )


    print("\nAnalysis completed.")


if __name__ == "__main__":
    main()