from pathlib import Path
import sqlite3
import sys

import numpy as np
import tensorflow as tf


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "backend"
    / "plant_health.db"
)

TEMPORAL_MODEL_PATH = (
    PROJECT_ROOT
    / "temporal"
    / "models"
    / "temporal_lstm_development.keras"
)

REAL_DATA_PATH = (
    PROJECT_ROOT
    / "temporal"
    / "data"
    / "real"
    / "real_temporal_observations.csv"
)


def result(name, passed, message=""):

    status = "PASS" if passed else "FAIL"

    print(
        f"{status:<6} | {name}"
    )

    if message:
        print(
            f"       {message}"
        )

    return passed


def main():

    print("\nPLANT HEALTH AI")
    print("FULL SYSTEM VALIDATION")
    print("=" * 65)

    tests = []


    # -------------------------------------------------
    # TEST 1 — DATABASE
    # -------------------------------------------------

    tests.append(
        result(
            "SQLite database exists",
            DATABASE_PATH.exists(),
            str(DATABASE_PATH)
        )
    )


    # -------------------------------------------------
    # TEST 2 — TEMPORAL MODEL
    # -------------------------------------------------

    tests.append(
        result(
            "Temporal LSTM model exists",
            TEMPORAL_MODEL_PATH.exists(),
            str(TEMPORAL_MODEL_PATH)
        )
    )


    # -------------------------------------------------
    # TEST 3 — REAL DATASET
    # -------------------------------------------------

    tests.append(
        result(
            "Real temporal dataset exists",
            REAL_DATA_PATH.exists(),
            str(REAL_DATA_PATH)
        )
    )


    # -------------------------------------------------
    # DATABASE TESTS
    # -------------------------------------------------

    if DATABASE_PATH.exists():

        try:

            connection = sqlite3.connect(
                DATABASE_PATH
            )

            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type='table'
                """
            )

            tables = [
                row[0]
                for row in cursor.fetchall()
            ]

            table_exists = (
                "plant_observations"
                in tables
            )

            tests.append(
                result(
                    "plant_observations table",
                    table_exists
                )
            )


            if table_exists:

                cursor.execute(
                    """
                    SELECT COUNT(*)
                    FROM plant_observations
                    """
                )

                observation_count = (
                    cursor.fetchone()[0]
                )

                tests.append(
                    result(
                        "Database contains observations",
                        observation_count > 0,
                        (
                            f"{observation_count} "
                            f"observations found"
                        )
                    )
                )


                cursor.execute(
                    """
                    SELECT COUNT(
                        DISTINCT plant_id
                    )
                    FROM plant_observations
                    """
                )

                plant_count = (
                    cursor.fetchone()[0]
                )

                tests.append(
                    result(
                        "Plant IDs available",
                        plant_count > 0,
                        (
                            f"{plant_count} "
                            f"unique Plant IDs"
                        )
                    )
                )


                cursor.execute(
                    """
                    SELECT plant_id,
                           COUNT(*) AS total
                    FROM plant_observations
                    GROUP BY plant_id
                    ORDER BY total DESC
                    LIMIT 1
                    """
                )

                row = cursor.fetchone()

                if row:

                    plant_id = row[0]
                    count = row[1]

                    tests.append(
                        result(
                            "Plant history retrieval",
                            True,
                            (
                                f"{plant_id}: "
                                f"{count} observations"
                            )
                        )
                    )


                    tests.append(
                        result(
                            "Temporal history requirement",
                            count >= 4,
                            (
                                f"Most populated plant "
                                f"has {count}/4 "
                                f"required observations"
                            )
                        )
                    )


            connection.close()


        except Exception as error:

            tests.append(
                result(
                    "Database integrity test",
                    False,
                    str(error)
                )
            )


    # -------------------------------------------------
    # TEMPORAL MODEL LOAD
    # -------------------------------------------------

    if TEMPORAL_MODEL_PATH.exists():

        try:

            model = (
                tf.keras.models.load_model(
                    TEMPORAL_MODEL_PATH
                )
            )

            tests.append(
                result(
                    "Temporal model loads",
                    True
                )
            )


            expected_shape = (
                1,
                4,
                2
            )


            test_input = np.array(
                [
                    [
                        [0, 0.95],
                        [0, 0.90],
                        [1, 0.80],
                        [1, 0.85]
                    ]
                ],
                dtype=np.float32
            )


            shape_ok = (
                test_input.shape
                == expected_shape
            )


            tests.append(
                result(
                    "Temporal input shape",
                    shape_ok,
                    str(test_input.shape)
                )
            )


            prediction = model.predict(
                test_input,
                verbose=0
            )


            output_value = float(
                prediction[0][0]
            )


            output_valid = (
                0.0
                <= output_value
                <= 1.0
            )


            tests.append(
                result(
                    "Temporal inference",
                    output_valid,
                    (
                        "Development model "
                        f"output = "
                        f"{output_value:.4f}"
                    )
                )
            )


        except Exception as error:

            tests.append(
                result(
                    "Temporal model test",
                    False,
                    str(error)
                )
            )


    # -------------------------------------------------
    # SUMMARY
    # -------------------------------------------------

    print("\n" + "=" * 65)
    print("VALIDATION SUMMARY")
    print("=" * 65)


    passed = sum(tests)

    total = len(tests)

    failed = (
        total - passed
    )


    print(
        f"\nTests executed : {total}"
    )

    print(
        f"Tests passed   : {passed}"
    )

    print(
        f"Tests failed   : {failed}"
    )


    if failed == 0:

        print(
            "\nSYSTEM VALIDATION STATUS: PASS"
        )

    else:

        print(
            "\nSYSTEM VALIDATION STATUS: "
            "ATTENTION REQUIRED"
        )


    print(
        "\nNOTE:"
        "\nA successful software validation "
        "does not imply that the temporal "
        "model is scientifically validated."
    )


if __name__ == "__main__":
    main()