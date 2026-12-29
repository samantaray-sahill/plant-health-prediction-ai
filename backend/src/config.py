from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset directories
DATASET_DIR = BASE_DIR / "dataset"
RAW_DATA_DIR = DATASET_DIR / "raw"
PROCESSED_DATA_DIR = DATASET_DIR / "processed"
TRAIN_DIR = DATASET_DIR / "train"
VALIDATION_DIR = DATASET_DIR / "validation"
TEST_DIR = DATASET_DIR / "test"

# Model directory
MODEL_DIR = BASE_DIR / "models"

# Results directory
RESULTS_DIR = BASE_DIR / "results"
GRAPHS_DIR = RESULTS_DIR / "graphs"
REPORTS_DIR = RESULTS_DIR / "reports"

# Image configuration
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32

# Dataset split
VALIDATION_SPLIT = 0.15
TEST_SPLIT = 0.15

# Random seed
RANDOM_SEED = 42