import pandas as pd
from pathlib import Path

# Data paths
ROOT = Path(__file__).resolve().parent.parent

RAW_DATA = ROOT / "data" / "raw"
PROCESSED_DATA = ROOT / "data" / "processed"

def normalize_municipality(series):
    """Normalize municipality names."""

    return (
        series.str.upper()
        .str.normalize("NFKD")
        .str.replace(r"[\u0300-\u036f]", "", regex=True)
        .str.replace(r"[^A-Z0-9]+", " ", regex=True)
        .str.replace(r"\bST\b", "SAINT", regex=True)
        .str.replace(r"\bSTE\b", "SAINTE", regex=True)
        .str.strip()
    )

def clean_tourism():
    """Clean tourism data."""

    tourism = pd.read_csv(
        RAW_DATA / "datatourisme-reg-naq.csv",
        sep=None,
        engine="python",
        encoding="utf-8-sig"
    )

    tourism.columns = tourism.columns.str.strip()

    tourism = tourism[[
        "URI_ID_du_POI",
        "Nom_du_POI",
        "Categories_de_POI",
        "Latitude",
        "Longitude",
        "Code_postal_et_commune"
    ]].copy()

    tourism = tourism.rename(columns={
        "URI_ID_du_POI": "poi_id",
        "Nom_du_POI": "poi_name",
        "Categories_de_POI": "poi_category",
        "Latitude": "latitude",
        "Longitude": "longitude"
    })

    # Split postal codes and municipality names
    tourism[["postal_code", "municipality"]] = (
        tourism["Code_postal_et_commune"]
        .str.split("#", n=1, expand=True)
    )

    tourism = tourism.drop(columns=["Code_postal_et_commune"])

    tourism["postal_code"] = tourism["postal_code"].str.strip()

    tourism["municipality"] = normalize_municipality(
        tourism["municipality"]
    )
    # Correct invalid postal code in Sare
    tourism.loc[
        (tourism["municipality"] == "SARE") &
        (tourism["postal_code"] == "6431"),
        "postal_code"
    ] = "64310"

    return tourism

def clean_postal_codes():
    """Clean postal code mapping data."""

    postal_codes = pd.read_csv(
        RAW_DATA / "codes-postaux.csv",
        sep=";",
        encoding="cp1252",
        dtype=str
    )

    postal_codes.columns = postal_codes.columns.str.strip()

    postal_codes = postal_codes[[
        "#Code_commune_INSEE",
        "Nom_de_la_commune",
        "Code_postal"
    ]].copy()

    postal_codes = postal_codes.rename(columns={
        "#Code_commune_INSEE": "insee_code",
        "Nom_de_la_commune": "municipality",
        "Code_postal": "postal_code"
    })

    postal_codes["insee_code"] = (
        postal_codes["insee_code"].str.strip().str.zfill(5)
    )

    postal_codes["postal_code"] = (
        postal_codes["postal_code"].str.strip().str.zfill(5)
    )

    postal_codes["municipality"] = normalize_municipality(
        postal_codes["municipality"]
    )

    postal_codes = postal_codes.drop_duplicates()

    return postal_codes

def main():
    PROCESSED_DATA.mkdir(parents=True, exist_ok=True)

    tourism = clean_tourism()
    postal_codes = clean_postal_codes()

    tourism.to_csv(
        PROCESSED_DATA / "tourism_clean.csv",
        index=False
    )

    postal_codes.to_csv(
        PROCESSED_DATA / "postal_codes_clean.csv",
        index=False
    )

    municipality_mapping = postal_codes.groupby(
        ["postal_code", "municipality"]
    )["insee_code"].nunique()

    print("Tourism:", tourism.shape)
    print("Postal codes:", postal_codes.shape)

    print("Invalid tourism postal codes:",
          (~tourism["postal_code"].str.fullmatch(r"\d{5}", na=False)).sum())

    print("Missing municipality names:",
          (tourism["municipality"].isna() | tourism["municipality"].eq("")).sum())

    print("Ambiguous municipality mappings:",
          (municipality_mapping > 1).sum())

    print("Tourism data cleaning completed successfully.")


if __name__ == "__main__":
    main()