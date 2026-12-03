from datetime import datetime
import json
import os
from pathlib import Path
import sys
import time
import requests

# Ensure project root is on sys.path when running scripts directly
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config_loader import load_config
from src.logger import get_logger

logger = get_logger(__name__)


def fetch_weather(config: dict, max_retries: int = 4, initial_delay: int = 2) -> dict | None:
    """
    Fetches weather data from Open-Meteo using configuration values,
    with retry logic, exponential backoff, and structured logging.
    """
    weather_cfg = config.get("weather_api", {})
    city = config.get("city", "Unknown")

    latitude = float(weather_cfg.get("latitude", 47.6062))
    longitude = float(weather_cfg.get("longitude", -122.3321))

    url = weather_cfg.get("base_url", "https://api.open-meteo.com/v1/forecast")
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": weather_cfg.get(
            "hourly_parameters",
            ["temperature_2m", "precipitation", "wind_speed_10m", "wind_gusts_10m"],
        ),
        "timezone": weather_cfg.get("timezone", "America/Los_Angeles"),
        "wind_speed_unit": weather_cfg.get("wind_speed_unit", "mph"),
        "temperature_unit": weather_cfg.get("temperature_unit", "fahrenheit"),
        "precipitation_unit": weather_cfg.get("precipitation_unit", "inch"),
    }
    timeout = weather_cfg.get("timeout_seconds", 10)

    for attempt in range(1, max_retries + 1):
        try:
            logger.info(
                "Fetching weather data for %s (Attempt %d/%d)...",
                city,
                attempt,
                max_retries,
            )
            response = requests.get(url, params=params, timeout=timeout)

            # Raise an exception for HTTP error codes (4xx, 5xx)
            response.raise_for_status()

            return response.json()

        except requests.exceptions.Timeout:
            delay = initial_delay * (2 ** (attempt - 1))
            if attempt == max_retries:
                logger.error(
                    "Max retries (%d) reached for %s. The request timed out permanently.",
                    max_retries,
                    city,
                )
                break
            logger.warning("Request timed out for %s. Retrying in %d seconds...", city, delay)
            time.sleep(delay)

        except requests.exceptions.HTTPError as http_err:
            status_code = response.status_code if "response" in locals() else "Unknown"
            logger.error("HTTP error occurred: %s (Status Code: %s)", http_err, status_code)

            if isinstance(status_code, int) and 400 <= status_code < 500 and status_code != 429:
                break

            delay = initial_delay * (2 ** (attempt - 1))
            if attempt < max_retries:
                logger.warning("Retrying after HTTP error in %d seconds...", delay)
                time.sleep(delay)

        except requests.exceptions.ConnectionError as conn_err:
            delay = initial_delay * (2 ** (attempt - 1))
            if attempt == max_retries:
                logger.error(
                    "Max retries (%d) reached after connection error: %s",
                    max_retries,
                    conn_err,
                )
                break
            logger.warning("Connection error (%s). Retrying in %d seconds...", conn_err, delay)
            time.sleep(delay)

        except requests.exceptions.RequestException as req_err:
            logger.error("An unrecoverable request error occurred: %s", req_err)
            break

    return None


def save_to_bronze(data: dict, bronze_dir: str = "data/bronze") -> None:
    """Saves raw weather JSON payload to the bronze directory."""
    os.makedirs(bronze_dir, exist_ok=True)

    filename = datetime.now().strftime("%Y-%m-%d.json")
    filepath = os.path.join(bronze_dir, filename)

    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        logger.info("Raw weather saved successfully to %s", filepath)
    except OSError as e:
        logger.error("Failed to write data to disk: %s", e)


def main() -> None:
    logger.info("Starting weather ingestion pipeline...")
    config = load_config()
    bronze_dir = config.get("paths", {}).get("bronze_dir", "data/bronze")

    weather = fetch_weather(config)

    if weather:
        save_to_bronze(weather, bronze_dir=bronze_dir)
    else:
        logger.error("Pipeline failed: No data received after all retry attempts.")


if __name__ == "__main__":
    main()