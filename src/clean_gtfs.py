import pandas as pd
from pathlib import Path

# Data paths
ROOT = Path(__file__).resolve().parent.parent

RAW_DATA = ROOT / "data" / "raw"
GTFS_DATA = RAW_DATA / "sncf_gtfs"
PROCESSED_DATA = ROOT / "data" / "processed"

def clean_stops():
    """Clean GTFS stops data."""

    stops = pd.read_csv(GTFS_DATA / "stops.txt")

    stops = stops.drop(columns=[
        "stop_desc",
        "zone_id",
        "stop_url"
    ])

    return stops

def clean_stop_times():
    """Clean GTFS stop times data."""

    stop_times = pd.read_csv(GTFS_DATA / "stop_times.txt")

    stop_times = stop_times.drop(columns=[
        "stop_headsign",
        "shape_dist_traveled"
    ])

    # Convert GTFS times to seconds
    stop_times["arrival_seconds"] = (
        pd.to_timedelta(stop_times["arrival_time"])
        .dt.total_seconds()
        .astype("int64")
    )

    stop_times["departure_seconds"] = (
        pd.to_timedelta(stop_times["departure_time"])
        .dt.total_seconds()
        .astype("int64")
    )

    stop_times = stop_times.drop(columns=[
        "arrival_time",
        "departure_time"
    ])

    return stop_times

def clean_trips():
    """Clean GTFS trips data."""

    trips = pd.read_csv(GTFS_DATA / "trips.txt")

    return trips[["trip_id", "route_id", "service_id"]]

def clean_routes():
    """Keep railway routes only."""

    routes = pd.read_csv(GTFS_DATA / "routes.txt")

    routes = routes[routes["route_type"] == 2]

    return routes[["route_id", "route_type"]]

def clean_calendar_dates():
    """Clean GTFS service dates."""

    calendar_dates = pd.read_csv(
        GTFS_DATA / "calendar_dates.txt"
    )

    calendar_dates = calendar_dates[
        calendar_dates["exception_type"] == 1
    ].copy()

    calendar_dates["date"] = pd.to_datetime(
        calendar_dates["date"],
        format="%Y%m%d"
    )

    return calendar_dates[["service_id", "date"]]

def main():
    PROCESSED_DATA.mkdir(parents=True, exist_ok=True)

    datasets = {
        "stops": clean_stops(),
        "stop_times": clean_stop_times(),
        "trips": clean_trips(),
        "routes": clean_routes(),
        "calendar_dates": clean_calendar_dates()
    }

    for name, df in datasets.items():
        df.to_csv(
            PROCESSED_DATA / f"{name}_clean.csv",
            index=False
        )

        print(f"{name}: {df.shape}")

    print("GTFS data cleaning completed successfully.")


if __name__ == "__main__":
    main()
