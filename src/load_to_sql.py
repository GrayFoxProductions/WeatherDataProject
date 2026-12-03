from pathlib import Path
import sqlite3
import sys
import pandas as pd

# Ensure project root is on sys.path when running scripts directly
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config_loader import load_config
from src.logger import get_logger

logger = get_logger(__name__)

REQUIRED_COLS = ["timestamp", "temp", "city"]
OPTIONAL_METRIC_COLS = ["precipitation", "wind_speed_10m", "wind_gusts_10m"]
ALL_WEATHER_COLS = ["timestamp", "city", "temp", *OPTIONAL_METRIC_COLS]


def resolve_project_path(path_value: str, base_dir: Path = PROJECT_ROOT) -> Path:
    """Resolve relative paths from config.json against the project root."""
    path = Path(path_value)
    return path if path.is_absolute() else base_dir / path


def get_latest_silver_file(silver_dir: Path) -> Path:
    """Return the most recently modified CSV file from the configured silver folder."""
    if not silver_dir.is_dir():
        raise FileNotFoundError(f"Directory not found: {silver_dir}")

    csv_files = [
        path for path in silver_dir.iterdir()
        if path.is_file() and path.suffix == ".csv"
    ]
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {silver_dir}. Run your cleaning step first.")

    return max(csv_files, key=lambda p: p.stat().st_mtime)


def create_connection(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(db_path)


def ensure_weather_columns(conn: sqlite3.Connection) -> None:
    """Add any new metric columns to an existing weather table if absent."""
    existing_cols = {
        row[1] for row in conn.execute("PRAGMA table_info(weather);").fetchall()
    }
    for col in OPTIONAL_METRIC_COLS:
        if col not in existing_cols:
            logger.info("Adding column '%s' to existing 'weather' table.", col)
            conn.execute(f"ALTER TABLE weather ADD COLUMN {col} REAL;")


def create_table(conn: sqlite3.Connection) -> None:
    create_sql = """
    CREATE TABLE IF NOT EXISTS weather (
        timestamp TEXT NOT NULL,
        city TEXT NOT NULL,
        temp REAL,
        precipitation REAL,
        wind_speed_10m REAL,
        wind_gusts_10m REAL,
        UNIQUE(timestamp, city)
    );
    """
    dedup_existing_sql = """
    DELETE FROM weather
    WHERE rowid NOT IN (
        SELECT MAX(rowid)
        FROM weather
        GROUP BY timestamp, city
    );
    """
    unique_index_sql = """
    CREATE UNIQUE INDEX IF NOT EXISTS idx_weather_ts_city
    ON weather(timestamp, city);
    """
    with conn:
        conn.execute(create_sql)
        ensure_weather_columns(conn)
        conn.execute(dedup_existing_sql)
        conn.execute(unique_index_sql)


def upsert_csv_to_sql(conn: sqlite3.Connection, csv_path: Path) -> None:
    logger.info("Loading data from %s into SQLite...", csv_path)
    df = pd.read_csv(csv_path)

    missing = [col for col in REQUIRED_COLS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in {csv_path}: {missing}")

    for col in OPTIONAL_METRIC_COLS:
        if col not in df.columns:
            logger.warning("Optional column '%s' missing in %s; setting to None.", col, csv_path.name)
            df[col] = None

    df = (
        df[ALL_WEATHER_COLS]
        .dropna(subset=["timestamp", "city"])
        .drop_duplicates(subset=["timestamp", "city"], keep="last")
    )
    logger.debug("Sample rows:\n%s", df.head().to_string(index=False))

    upsert_sql = """
    INSERT INTO weather (
        timestamp,
        city,
        temp,
        precipitation,
        wind_speed_10m,
        wind_gusts_10m
    )
    SELECT
        timestamp,
        city,
        temp,
        precipitation,
        wind_speed_10m,
        wind_gusts_10m
    FROM _weather_stage
    WHERE timestamp IS NOT NULL AND city IS NOT NULL
    ON CONFLICT(timestamp, city) DO UPDATE SET
        temp = excluded.temp,
        precipitation = excluded.precipitation,
        wind_speed_10m = excluded.wind_speed_10m,
        wind_gusts_10m = excluded.wind_gusts_10m;
    """

    with conn:
        conn.execute("DROP TABLE IF EXISTS _weather_stage;")
        df.to_sql("_weather_stage", conn, if_exists="replace", index=False)
        conn.execute(upsert_sql)
        conn.execute("DROP TABLE IF EXISTS _weather_stage;")

    logger.info("Upserted %d unique rows into 'weather' table.", len(df))


def run_data_quality_checks(conn: sqlite3.Connection) -> None:
    """Run row-count, duplicate-key, and null-value checks on the weather table."""
    cursor = conn.cursor()

    # 1. Row-count check
    row_count = cursor.execute("SELECT COUNT(*) FROM weather;").fetchone()[0]
    if row_count == 0:
        raise ValueError("Data quality check failed: 'weather' table has 0 rows.")

    # 2. Duplicate composite-key check
    dup_groups = cursor.execute(
        """
        SELECT timestamp, city, COUNT(*) AS cnt
        FROM weather
        GROUP BY timestamp, city
        HAVING COUNT(*) > 1;
        """
    ).fetchall()
    if dup_groups:
        raise ValueError(
            f"Data quality check failed: found {len(dup_groups)} duplicate (timestamp, city) keys."
        )

    # 3. Null / blank check on required columns
    null_counts = cursor.execute(
        """
        SELECT
            SUM(CASE WHEN timestamp IS NULL OR TRIM(timestamp) = '' THEN 1 ELSE 0 END) AS null_timestamp,
            SUM(CASE WHEN city IS NULL OR TRIM(city) = '' THEN 1 ELSE 0 END) AS null_city,
            SUM(CASE WHEN temp IS NULL THEN 1 ELSE 0 END) AS null_temp
        FROM weather;
        """
    ).fetchone()
    null_timestamp, null_city, null_temp = [n or 0 for n in null_counts]

    if null_timestamp > 0 or null_city > 0 or null_temp > 0:
        raise ValueError(
            "Data quality check failed: null/blank values detected "
            f"(timestamp={null_timestamp}, city={null_city}, temp={null_temp})."
        )

    # 4. Informational null check on optional weather metrics
    opt_nulls = cursor.execute(
        """
        SELECT
            SUM(CASE WHEN precipitation IS NULL THEN 1 ELSE 0 END) AS null_precip,
            SUM(CASE WHEN wind_speed_10m IS NULL THEN 1 ELSE 0 END) AS null_wind_speed,
            SUM(CASE WHEN wind_gusts_10m IS NULL THEN 1 ELSE 0 END) AS null_wind_gusts
        FROM weather;
        """
    ).fetchone()
    null_precip, null_wind_speed, null_wind_gusts = [n or 0 for n in opt_nulls]
    if null_precip > 0 or null_wind_speed > 0 or null_wind_gusts > 0:
        logger.warning(
            "Null counts in optional metric columns: precipitation=%d, wind_speed_10m=%d, wind_gusts_10m=%d",
            null_precip,
            null_wind_speed,
            null_wind_gusts,
        )

    logger.info(
        "Data quality checks passed: %d rows, 0 duplicate keys, 0 nulls in %s.",
        row_count,
        REQUIRED_COLS,
    )


def quick_check(conn: sqlite3.Connection) -> None:
    cursor = conn.cursor()
    rows = cursor.execute(
        """
        SELECT timestamp, city, temp, precipitation, wind_speed_10m, wind_gusts_10m
        FROM weather
        ORDER BY timestamp DESC
        LIMIT 5;
        """
    ).fetchall()
    logger.info("Last 5 records:")
    for row in rows:
        logger.info("%s", row)


def main() -> None:
    config = load_config()
    paths_cfg = config["paths"]
    silver_dir = resolve_project_path(paths_cfg["silver_dir"])
    db_path = resolve_project_path(paths_cfg["database_path"])

    logger.info("Connecting to SQLite database at %s...", db_path)
    conn = create_connection(db_path)
    try:
        create_table(conn)
        csv_path = get_latest_silver_file(silver_dir)
        upsert_csv_to_sql(conn, csv_path)
        run_data_quality_checks(conn)
        quick_check(conn)
    except Exception:
        logger.exception("Pipeline failed during SQL load.")
        raise
    finally:
        conn.close()
        logger.info("SQLite connection closed.")


if __name__ == "__main__":
    main()