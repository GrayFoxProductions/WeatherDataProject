from datetime import datetime
import json
from pathlib import Path
import sys
import pandas as pd

# Ensure project root is on sys.path when running scripts directly
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config_loader import load_config
from src.logger import get_logger

logger = get_logger(__name__)

OPTIONAL_HOURLY_FIELDS = {
    "precipitation": "precipitation",
    "wind_speed_10m": "wind_speed_10m",
    "wind_gusts_10m": "wind_gusts_10m",
}


def resolve_project_path(path_value: str, base_dir: Path = PROJECT_ROOT) -> Path:
    """Resolve relative paths from config.json against the project root."""
    path = Path(path_value)
    return path if path.is_absolute() else base_dir / path


def get_latest_bronze_file(bronze_folder: Path) -> Path:
    """
    Finds the most recent JSON file in the bronze folder using pathlib.
    """
    if not bronze_folder.exists():
        raise FileNotFoundError(f"Bronze folder not found: {bronze_folder}")

    json_files = list(bronze_folder.glob("*.json"))
    if not json_files:
        raise FileNotFoundError(f"No JSON files found in bronze layer: {bronze_folder}")

    return max(json_files, key=lambda f: f.stat().st_mtime)


def clean_weather_data(filepath: Path, city_name: str) -> pd.DataFrame:
    """
    Loads raw Open-Meteo JSON and transforms it into a Pandas DataFrame.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        raw_json = json.load(f)

    hourly = raw_json.get("hourly", {})
    if not hourly or "time" not in hourly or "temperature_2m" not in hourly:
        raise ValueError("Missing 'hourly' data or required keys in JSON.")

    timestamps = hourly["time"]
    row_count = len(timestamps)

    data = {
        "timestamp": timestamps,
        "temp": hourly["temperature_2m"],
    }

    for source_key, target_col in OPTIONAL_HOURLY_FIELDS.items():
        if source_key in hourly:
            data[target_col] = hourly[source_key]
        else:
            logger.warning("Optional hourly key '%s' missing in %s; filling with nulls.", source_key, filepath.name)
            data[target_col] = [None] * row_count

    df = pd.DataFrame(data)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["city"] = city_name

    ordered_cols = [
        "timestamp",
        "city",
        "temp",
        "precipitation",
        "wind_speed_10m",
        "wind_gusts_10m",
    ]
    return df[ordered_cols]


def save_to_silver(df: pd.DataFrame, silver_folder: Path) -> Path:
    """
    Saves the cleaned DataFrame to a CSV file in the silver layer.
    """
    silver_folder.mkdir(parents=True, exist_ok=True)

    today_str = datetime.now().strftime("%Y-%m-%d")
    filepath = silver_folder / f"clean_{today_str}.csv"

    df.to_csv(filepath, index=False)
    logger.info("Cleaned data saved to %s", filepath)
    return filepath


def main() -> None:
    logger.info("Loading configuration and latest bronze file...")
    try:
        config = load_config()
        city_name = config.get("city", "Unknown")
        paths_cfg = config.get("paths", {})

        bronze_folder = resolve_project_path(paths_cfg.get("bronze_dir", "data/bronze"))
        silver_folder = resolve_project_path(paths_cfg.get("silver_dir", "data/silver"))

        bronze_path = get_latest_bronze_file(bronze_folder)
        logger.info("Using bronze file: %s", bronze_path)

        logger.info("Transforming weather data for %s with Pandas...", city_name)
        df = clean_weather_data(bronze_path, city_name=city_name)
        logger.info("Total rows processed: %d", len(df))

        logger.info("Saving to silver layer as CSV...")
        save_to_silver(df, silver_folder=silver_folder)
        logger.info("Silver layer updated successfully.")
    except Exception:
        logger.exception("Pipeline failed during weather transformation.")
        raise


if __name__ == "__main__":
    main()