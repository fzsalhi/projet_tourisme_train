# Tourisme en train en France 

Défi proposé par la **Fondation SNCF**, partenaire de l'**Open Data University**.

## Contexte

En 2022, le tourisme a émis 97 millions de tonnes de CO₂ en France, dont 69 % liés au transport. Un trajet de 500 km en train émet près de 10 fois moins de CO₂ qu'en voiture individuelle.

Pourtant, le train n'est pas toujours le premier choix des voyageurs : destinations mal connues, manque d'informations sur les activités touristiques et difficultés à organiser ses déplacements.

Avec plus de 3 000 gares et un réseau ferroviaire dense, la SNCF souhaite rendre les destinations desservies plus accessibles et plus attractives.

## Problématique générale

**Comment faciliter et encourager le tourisme en train en France ?**

## Problématique principale

**Dans quelle mesure le réseau ferroviaire permet-il de développer un tourisme de proximité accessible, attractif et durable ?**

## Objectifs du projet

- Identifier les destinations touristiques accessibles en train depuis une ville de départ choisie, selon la durée de trajet souhaitée.
- Analyser les temps de trajet et la fréquence des trains.
- Comparer l'impact environnemental du train et de la voiture individuelle.
- Identifier les points d'intérêt et les activités touristiques situés à proximité des gares.
- Recommander des destinations selon les préférences et les contraintes des voyageurs.

## Hypothèses de recherche

| Hypothèse | Formulation |
|---|---|
| **H1 – Accessibilité ferroviaire** | Le réseau ferroviaire permet d'accéder à un grand nombre de destinations touristiques en Nouvelle-Aquitaine depuis Bordeaux, même avec une durée de trajet limitée. |
| **H2 – Fréquence ferroviaire** | Les destinations présentant une offre touristique importante bénéficient généralement d'une meilleure desserte ferroviaire. |
| **H3 – Impact environnemental** | Le train permet de réduire les émissions de CO₂ par rapport à la voiture individuelle pour un même voyage. |
| **H4 – Proximité touristique** | Les gares desservant des destinations touristiques disposent de points d'intérêt et d'activités touristiques accessibles à proximité, sans utiliser de voiture. |
## Data Sources and Licenses

| Dataset | Provider | License |
|---|---|---|
| [SNCF GTFS](https://data.sncf.com/explore/dataset/horaires-sncf/) | SNCF Voyageurs | ODbL 1.0 |
| [Railway stations](https://data.sncf.com/explore/dataset/gares-de-voyageurs/) | SNCF Gares & Connexions | ODbL 1.0 |
| [DATAtourisme](https://www.datatourisme.fr/) | DATAtourisme and local tourism data producers | Open Licence 2.0 |
| [Postal codes](https://www.data.gouv.fr/datasets/base-officielle-des-codes-postaux) | La Poste | Open Licence 2.0 |

Railway schedule coverage: November 26, 2026 – April 30, 2027.

The original datasets have been cleaned, filtered and merged.
The datasets used for deployment are available in the `deployment/` directory.

- [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)
- [DATAtourisme reuse conditions](https://www.datatourisme.fr/utiliser-les-donnees/)

## Disclaimer

Independent academic project developed as part of the Open Data University – Tourisme en train challenge.

This application is not an official SNCF service. Results are based on scheduled railway services, not real-time traffic information.
