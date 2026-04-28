from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "omate.db"

DEFAULT_PATIENT_ID = "P-1001"
STREAM_INTERVAL_SECONDS = 1.5
