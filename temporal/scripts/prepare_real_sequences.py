import os
from pathlib import Path
import numpy as np
import pandas as pd

# =========================================================
# PATHS
# =========================================================
PROJECT_ROOT = Path(__file__).resolve().parents[2]
REAL_DATA_PATH = PROJECT_ROOT / "temporal" / "data" / "real" / "real_temporal_observations.csv"
OUTPUT_DIR = PROJECT_ROOT / "temporal" / "data" / "processed" / "real"

# =========================================================
# SETTINGS
# =========================================================
SEQUENCE_LENGTH = 4
MIN_OBSERVATIONS_REQUIRED = SEQUENCE_LENGTH + 1  # Need at least 5 observations per plant

def main():
    print("=" * 60)
    print("REAL TEMPORAL DATA VALIDATION & SEQUENCE BUILDER")
    print("=" * 60)

    if not REAL_DATA_PATH.exists():
        print(f"File not found: {REAL_DATA_PATH}")
        print("Please complete Checkpoint 11 first.")
        return

    df = pd.read_csv(REAL_DATA_PATH)
    if df.empty:
        print("real_temporal_observations.csv is currently empty.")
        print("STATUS: NOT READY FOR RELIABLE REAL LSTM TRAINING")
        return

    # Basic cleanup
    df["collection_date"] = pd.to_datetime(df["collection_date"], errors="coerce")
    df = df.dropna(subset=["plant_id", "collection_date", "health_state", "confidence"])
    df = df.sort_values(by=["plant_id", "collection_date", "observation_number"])

    total_obs = len(df)
    unique_plants = df["plant_id"].nunique()
    obs_per_plant = df["plant_id"].value_counts()

    print(f"Valid observations: {total_obs}")
    print(f"Independent plants: {unique_plants}")
    print("\nHealth states:")
    print(df["health_state"].value_counts().to_string())
    print("\nObservations per plant:")
    print(obs_per_plant.to_string())

    eligible_plants = obs_per_plant[obs_per_plant >= MIN_OBSERVATIONS_REQUIRED].index.tolist()
    print(f"\nEligible plants (>= {MIN_OBSERVATIONS_REQUIRED} observations): {len(eligible_plants)}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if len(eligible_plants) == 0:
        print(f"\nNo plants meet the minimum threshold of {MIN_OBSERVATIONS_REQUIRED} observations.")
        print("STATUS: NOT READY FOR RELIABLE REAL LSTM TRAINING")
        return

    # Generate sliding window sequences
    sequences_X = []
    targets_y = []
    metadata = []

    for pid in eligible_plants:
        plant_df = df[df["plant_id"] == pid].copy()
        
        # Binary state encoding: 0 = Healthy, 1 = Diseased
        state_encoded = plant_df["health_state"].apply(lambda s: 1.0 if "disease" in str(s).lower() else 0.0).values
        conf_scaled = (plant_df["confidence"].values / 100.0).astype(float)
        features = np.column_stack([state_encoded, conf_scaled])

        species = plant_df["species"].iloc[0] if "species" in plant_df.columns else "Unknown"

        for i in range(len(features) - SEQUENCE_LENGTH):
            X_seq = features[i : i + SEQUENCE_LENGTH]
            y_target = state_encoded[i + SEQUENCE_LENGTH]

            sequences_X.append(X_seq)
            targets_y.append(y_target)

            metadata.append({
                "plant_id": pid,
                "species": species,
                "input_start": i + 1,
                "input_end": i + SEQUENCE_LENGTH,
                "target_obs": i + SEQUENCE_LENGTH + 1,
                "target_state": "Diseased" if y_target == 1.0 else "Healthy"
            })

    X = np.array(sequences_X, dtype=np.float32)
    y = np.array(targets_y, dtype=np.float32)
    meta_df = pd.DataFrame(metadata)

    # Save outputs
    df.to_csv(OUTPUT_DIR / "clean_real_temporal_data.csv", index=False)
    np.save(OUTPUT_DIR / "X_real_sequences.npy", X)
    np.save(OUTPUT_DIR / "y_real_targets.npy", y)
    meta_df.to_csv(OUTPUT_DIR / "real_sequence_metadata.csv", index=False)

    print("\n" + "-" * 60)
    print(f"X shape: {X.shape}")
    print(f"y shape: {y.shape}")
    print(f"Total sequences: {len(X)}")
    print("\nTarget distribution:")
    print(meta_df["target_state"].value_counts().to_string())

    if len(eligible_plants) < 9 or total_obs < 45:
        print("\nSTATUS: NOT READY FOR RELIABLE REAL LSTM TRAINING (Pilot collection phase)")
    else:
        print("\nSTATUS: READY FOR SPLIT AND REAL EVALUATION")

if __name__ == "__main__":
    main()