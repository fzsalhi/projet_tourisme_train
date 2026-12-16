import argparse
import pandas as pd
from pathlib import Path

# Data paths
ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DATA = ROOT / "data" / "processed"

BORDEAUX_UIC = "87581009"

NOUVELLE_AQUITAINE = [
    "16", "17", "19", "23", "24", "33",
    "40", "47", "64", "79", "86", "87"
]


def load_data():
    """Load merged railway data."""

    railway = pd.read_csv(
        PROCESSED_DATA / "railway_data.csv",
        dtype={
            "uic_code": str,
            "insee_code": str,
            "trip_id": str,
            "service_id": str
        }
    )

    service_dates = pd.read_csv(
        PROCESSED_DATA / "railway_service_dates.csv",
        dtype={"service_id": str},
        parse_dates=["date"]
    )

    return railway, service_dates


def find_accessible_destinations(
    railway,
    service_dates,
    travel_date,
    max_duration,
    origin_uic=BORDEAUX_UIC
):
    """Find accessible tourist destinations by direct train."""

    travel_date = pd.Timestamp(travel_date).normalize()

    if max_duration <= 0:
        raise ValueError("Maximum duration must be positive.")

    if not (
        service_dates["date"].min()
        <= travel_date
        <= service_dates["date"].max()
    ):
        raise ValueError("Travel date is outside the GTFS coverage.")

    # Identify departure stops
    departures = railway[
        (railway["uic_code"] == origin_uic) &
        (railway["pickup_type"] == 0)
    ][[
        "trip_id",
        "service_id",
        "stop_sequence",
        "departure_seconds"
    ]].copy()

    if departures.empty:
        raise ValueError("No departure stops found.")

    # Account for departures after midnight
    max_day_offset = int(
        departures["departure_seconds"].max() // 86400
    )

    active_services = service_dates[
        service_dates["date"].between(
            travel_date - pd.Timedelta(days=max_day_offset),
            travel_date
        )
    ]

    departures = departures.merge(
        active_services,
        on="service_id",
        how="inner"
    )

    departures["departure_datetime"] = (
        departures["date"] +
        pd.to_timedelta(
            departures["departure_seconds"],
            unit="s"
        )
    )

    departures = departures[
        departures["departure_datetime"].dt.normalize()
        == travel_date
    ]

    departures = departures.rename(columns={
        "stop_sequence": "departure_sequence"
    })

    # Select tourist destination stops
    destinations = railway[
        (railway["drop_off_type"] == 0) &
        (railway["uic_code"] != origin_uic) &
        (
            railway["insee_code"].str[:2]
            .isin(NOUVELLE_AQUITAINE)
        ) &
        (railway["poi_count"] > 0)
    ][[
        "trip_id",
        "station_id",
        "station_name",
        "uic_code",
        "insee_code",
        "stop_lat",
        "stop_lon",
        "stop_sequence",
        "arrival_seconds",
        "poi_count"
    ]].copy()

    # Find destinations on the same train
    journeys = departures.merge(
        destinations,
        on="trip_id",
        how="inner"
    )

    journeys = journeys[
        journeys["stop_sequence"] >
        journeys["departure_sequence"]
    ].copy()

    # Calculate travel duration
    journeys["duration_minutes"] = (
        journeys["arrival_seconds"] -
        journeys["departure_seconds"]
    ) / 60

    journeys = journeys[
        (journeys["duration_minutes"] > 0) &
        (journeys["duration_minutes"] <= max_duration)
    ].copy()

    journeys["arrival_datetime"] = (
        journeys["date"] +
        pd.to_timedelta(
            journeys["arrival_seconds"],
            unit="s"
        )
    )

    # Keep the fastest journey per destination station
    results = (
        journeys.sort_values([
            "duration_minutes",
            "departure_datetime"
        ])
        .drop_duplicates(subset="station_id")
        .copy()
    )

    results["poi_count"] = results["poi_count"].astype(int)

    results["duration_minutes"] = (
        results["duration_minutes"].round(2)
    )

    results = results[[
        "station_name",
        "uic_code",
        "insee_code",
        "stop_lat",
        "stop_lon",
        "departure_datetime",
        "arrival_datetime",
        "duration_minutes",
        "poi_count",
        "trip_id"
    ]]

    return results.reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser(
        description="Analyse direct train accessibility."
    )

    parser.add_argument("--date", required=True)
    parser.add_argument("--max-duration", type=int, required=True)
    parser.add_argument("--origin", default=BORDEAUX_UIC)

    args = parser.parse_args()

    railway, service_dates = load_data()

    results = find_accessible_destinations(
        railway,
        service_dates,
        args.date,
        args.max_duration,
        args.origin
    )

    results.to_csv(
        PROCESSED_DATA / "accessible_destinations.csv",
        index=False
    )

    print("\n--- Train accessibility ---")
    print("Origin UIC:", args.origin)
    print("Travel date:", args.date)
    print("Maximum duration:", args.max_duration, "minutes")
    print("Accessible stations:", len(results))
    print("Accessible municipalities:",
          results["insee_code"].nunique())

    print("\n--- Accessible destinations ---")
    print(
        results[[
            "station_name",
            "duration_minutes",
            "poi_count"
        ]].to_string(index=False)
    )

    print("\nAccessibility analysis completed successfully.")


if __name__ == "__main__":
    main()