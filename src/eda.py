from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

RACINE = Path(__file__).resolve().parent.parent
DATA, FIG = RACINE / "data", RACINE / "figures"
FIG.mkdir(exist_ok=True)

gares = pd.read_csv(DATA / "gares_naq_propre.csv")
poi = pd.read_csv(DATA / "poi_visite_propre.csv")
basilic = pd.read_csv(DATA / "basilic.csv", low_memory=False)

# 1. Types de lieux
types = poi["categories"].str.split(", ").explode()
types = types[~types.isin(["PointOfInterest", "PlaceOfInterest"])]  # catégories trop générales
top = types.value_counts().head(15)
print(top)
top.sort_values().plot.barh(figsize=(8, 6), title="Types de lieux de visite (DATAtourisme)")
plt.tight_layout(); plt.savefig(FIG / "eda_types_lieux.png", dpi=150); plt.close()

# 2. Répartition par département
poi["dep"] = poi["Code_postal_et_commune"].astype(str).str[:2]
DEP_NAQ = ["16", "17", "19", "23", "24", "33", "40", "47", "64", "79", "86", "87"]
poi = poi[poi["dep"].isin(DEP_NAQ)]
gares["dep"] = gares["dep"].astype(str)
recap = pd.DataFrame({
    "gares": gares["dep"].value_counts(),
    "lieux": poi["dep"].value_counts(),
}).fillna(0).astype(int)
recap["lieux_par_gare"] = (recap["lieux"] / recap["gares"]).round(1)
print(recap.sort_values("lieux", ascending=False))
recap[["gares", "lieux"]].plot.bar(subplots=True, figsize=(9, 6), legend=False,
                                   title=["Gares par département", "Lieux de visite par département"])
plt.tight_layout(); plt.savefig(FIG / "eda_departements.png", dpi=150); plt.close()

# 3. Carte simple
plt.figure(figsize=(7, 8))
plt.scatter(poi["lon"], poi["lat"], s=1, alpha=0.3, label="Lieux de visite")
plt.scatter(gares["lon"], gares["lat"], s=12, c="red", label="Gares")
plt.legend(); plt.title("Gares et lieux de visite en Nouvelle-Aquitaine")
plt.xlabel("Longitude"); plt.ylabel("Latitude")
plt.tight_layout(); plt.savefig(FIG / "eda_carte.png", dpi=150); plt.close()

# 4. Comparaison des sources
print("\nLieux DATAtourisme :", len(poi), "| lieux Basilic :", len(basilic))