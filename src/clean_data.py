from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
DEP_NAQ = [16, 17, 19, 23, 24, 33, 40, 47, 64, 79, 86, 87]

# ---------- Gares ----------
gares = pd.read_csv(DATA / "gares.csv")
gares[["lat", "lon"]] = gares["Position géographique"].str.split(",", expand=True).astype(float)
gares["dep"] = gares["Code commune"] // 1000
gares = gares[gares["dep"].isin(DEP_NAQ)]
gares = gares[["Nom_Gare", "Code_UIC", "Code commune", "dep", "lat", "lon"]]
gares.to_csv(DATA / "gares_naq_propre.csv", index=False)
print("Gares en Nouvelle-Aquitaine :", len(gares))

# ---------- DATAtourisme ----------
poi = pd.read_csv(DATA / "poi_naq.csv", low_memory=False)
poi = poi[["Nom_du_POI", "Categories_de_POI", "Latitude", "Longitude",
           "Code_postal_et_commune", "URI_ID_du_POI"]]
poi = poi.dropna(subset=["Latitude", "Longitude"]).drop_duplicates("URI_ID_du_POI")
# catégories séparées par | : on garde le nom après le #
poi["categories"] = poi["Categories_de_POI"].str.findall(r"#(\w+)").str.join(", ")

VISITE = ["CulturalSite", "Museum", "Castle", "ReligiousSite", "RemarkableBuilding",
          "NaturalHeritage", "ParkAndGarden", "Monument", "ArcheologicalSite",
          "InterpretationCentre", "Zoo", "ThemePark"]
poi["visite"] = poi["categories"].str.contains("|".join(VISITE), na=False)
poi_visite = poi[poi["visite"]].rename(columns={"Nom_du_POI": "nom",
                                                "Latitude": "lat", "Longitude": "lon"})
poi_visite["source"] = "DATAtourisme"
poi_visite.to_csv(DATA / "poi_visite_propre.csv", index=False)
print("DATAtourisme : lieux de visite =", len(poi_visite), "sur", len(poi))
print(poi["categories"].str.split(", ").explode().value_counts().head(40))

# ---------- Basilic ----------
basilic = pd.read_csv(DATA / "basilic.csv", low_memory=False)
cols = {c.lower(): c for c in basilic.columns}
col_lat = next(c for k, c in cols.items() if "latitude" in k)
col_lon = next(c for k, c in cols.items() if "longitude" in k)
col_nom = next((c for k, c in cols.items() if k.startswith("nom")), basilic.columns[0])
col_reg = next((c for k, c in cols.items() if "gion" in k), None)

if col_reg:
    basilic = basilic[basilic[col_reg].astype(str).str.contains("Nouvelle-Aquitaine", na=False)]
basilic = basilic.rename(columns={col_nom: "nom", col_lat: "lat", col_lon: "lon"})
basilic["lat"] = pd.to_numeric(basilic["lat"], errors="coerce")
basilic["lon"] = pd.to_numeric(basilic["lon"], errors="coerce")
basilic = basilic.dropna(subset=["lat", "lon"]).drop_duplicates()
basilic["source"] = "Basilic"
basilic.to_csv(DATA / "basilic_naq_propre.csv", index=False)
print("Basilic en Nouvelle-Aquitaine :", len(basilic))