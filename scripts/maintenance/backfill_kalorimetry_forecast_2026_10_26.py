"""Restore one archived Open-Meteo model run needed for the 2026-10-26 week.

Run without --apply for a read-only preflight. The archived run identifier is
the model initialization time in UTC, not a fabricated time for a live fetch.
"""

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import requests
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from core.db.connect import get_session_pg  # noqa: E402
from moduly.apps.meteo.database.models import MeteoForecastHourly  # noqa: E402
from moduly.apps.meteo.meteo_sync import (  # noqa: E402
    FORECAST_HOURLY_VARIABLES,
    LAT,
    LON,
)
from moduly.mereni.kalorimetry.kalorimetry_prediction import (  # noqa: E402
    build_kalorimetry_weekly_forecast_period,
)
from moduly.mereni.kalorimetry.production_dry_run import (  # noqa: E402
    PRAGUE_TIMEZONE,
    load_latest_forecast_hdd_24h,
    required_kalorimetry_forecast_utc_hours,
)

RUN_AT = datetime(2026, 10, 25, 0, 0)
WEEK_START = datetime(2026, 10, 26, 12, 0)
API_URL = "https://single-runs-api.open-meteo.com/v1/forecast"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    period = build_kalorimetry_weekly_forecast_period(WEEK_START)
    required = required_kalorimetry_forecast_utc_hours(period)
    assert len(required) == 168
    raw_start = required[0] - timedelta(hours=23)
    raw_end = required[-1]
    period_start_utc = period.start.replace(tzinfo=PRAGUE_TIMEZONE).astimezone(UTC).replace(tzinfo=None)
    if RUN_AT >= period_start_utc:
        raise RuntimeError("Archived run is not before forecast week")

    response = requests.get(
        API_URL,
        params={
            "latitude": LAT,
            "longitude": LON,
            "hourly": ",".join(FORECAST_HOURLY_VARIABLES),
            "run": RUN_AT.strftime("%Y-%m-%dT%H:%M"),
            "forecast_days": 9,
            "timezone": "UTC",
        },
        timeout=60,
    )
    response.raise_for_status()
    data = response.json()
    hourly = data["hourly"]
    times = [datetime.fromisoformat(value) for value in hourly["time"]]
    if times != [RUN_AT + timedelta(hours=i) for i in range(216)]:
        raise RuntimeError("Archived model run has an unexpected time axis")
    if raw_start < times[0] or raw_end > times[-1]:
        raise RuntimeError("Archived run does not cover the full rolling window")
    if any(len(hourly[key]) != len(times) for key in FORECAST_HOURLY_VARIABLES):
        raise RuntimeError("Archived weather variable lengths do not agree")

    rows = []
    for index, timestamp in enumerate(times):
        temperature = hourly["temperature_2m"][index]
        if temperature is None:
            raise RuntimeError("Archived run contains a missing temperature")
        rows.append(
            {
                "forecast_run_at": RUN_AT,
                "datetime_hour": timestamp,
                "temperature": temperature,
                "apparent_temperature": hourly["apparent_temperature"][index],
                "relative_humidity": hourly["relative_humidity_2m"][index],
                "precipitation": hourly["precipitation"][index],
                "snowfall": hourly["snowfall"][index],
                "cloud_cover": hourly["cloud_cover"][index],
                "wind_speed": hourly["wind_speed_10m"][index],
                "surface_pressure": hourly["surface_pressure"][index],
                "heating_degree_hours": max(0, 18 - temperature),
                "cooling_degree_hours": max(0, temperature - 22),
            }
        )
    fingerprint = hashlib.sha256(
        json.dumps(rows, sort_keys=True, default=str, separators=(",", ":")).encode()
    ).hexdigest()
    print(f"source={API_URL}")
    print(f"model_initialization_utc={RUN_AT.isoformat()}")
    print(f"rows={len(rows)} required_raw_hours={(raw_end - raw_start).days * 24 + (raw_end - raw_start).seconds // 3600 + 1}")
    print(f"data_sha256={fingerprint}")

    session = get_session_pg()
    try:
        latest = session.execute(
            select(func.max(MeteoForecastHourly.forecast_run_at)).where(
                MeteoForecastHourly.forecast_run_at < period_start_utc
            )
        ).scalar_one_or_none()
        existing = session.execute(
            select(func.count()).select_from(MeteoForecastHourly).where(
                MeteoForecastHourly.forecast_run_at == RUN_AT
            )
        ).scalar_one()
        print(f"previous_selected_run={latest.isoformat() if latest else 'none'} existing_target_rows={existing}")
        if latest is not None and latest > RUN_AT:
            raise RuntimeError("A newer pre-week run exists; insertion would not be selected")
        if existing:
            raise RuntimeError("Target run already exists; refusing to overwrite or merge")
        if not args.apply:
            print("dry_run=ok; no database writes")
            return
        session.execute(insert(MeteoForecastHourly).values(rows))
        session.commit()
        print(f"inserted_rows={len(rows)}")
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

    selected_run, covered = load_latest_forecast_hdd_24h(forecast_period=period)
    print(f"verified_selected_run={selected_run.isoformat() if selected_run else 'none'}")
    print(f"verified_covered_hours={len(covered)}/{len(required)}")
    if selected_run != RUN_AT or len(covered) != len(required):
        raise RuntimeError("Post-write forecast coverage verification failed")


if __name__ == "__main__":
    main()
