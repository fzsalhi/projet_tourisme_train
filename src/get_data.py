from pathlib import Path
import requests
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(exist_ok=True)

# 1. Gares SNCF
url_gares = "https://www.data.gouv.fr/fr/datasets/r/cbacca02-6925-4a46-aab6-7194debbb9b7"
gares = pd.read_csv(url_gares, sep=None, engine="python")
gares.to_csv(DATA / "gares.csv", index=False)
print("Gares :", gares.shape)

# 2. DATAtourisme Nouvelle-Aquitaine
url_dt = "https://www.data.gouv.fr/fr/datasets/r/734a4e86-d571-48f6-bdc0-596914066606"
poi = pd.read_csv(url_dt, low_memory=False)
poi.to_csv(DATA / "poi_naq.csv", index=False)
print("DATAtourisme :", poi.shape)

# 3. Basilic 
api = "https://www.data.gouv.fr/api/1/datasets/base-des-lieux-et-equipements-culturels-basilic/"
ressources = requests.get(api, timeout=60).json()["resources"]
csv = [r for r in ressources if r.get("format", "").lower() == "csv"]
print("Fichier Basilic utilisé :", csv[0]["title"])
basilic = pd.read_csv(csv[0]["url"], sep=None, engine="python")
basilic.to_csv(DATA / "basilic.csv", index=False)
print("Basilic :", basilic.shape)
print(basilic.columns.tolist())