set -e

pip install -r requirements.txt

mkdir -p data/processed

for file in deployment/*.csv.gz; do
    gzip -dc "$file" > "data/processed/$(basename "$file" .gz)"
done
