const map = L.map("map").setView(origin, 8);

L.tileLayer(
    "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    {
        attribution: "&copy; OpenStreetMap contributors",
        maxZoom: 19
    }
).addTo(map);

L.marker(origin)
    .addTo(map)
    .bindPopup("Bordeaux Saint-Jean");

const destinationLayer = L.layerGroup().addTo(map);

const slider = document.getElementById("duration");
const durationValue = document.getElementById("duration-value");
const count = document.getElementById("count");

function getColor(duration) {
    if (duration <= 30) return "#15803d";
    if (duration <= 60) return "#84cc16";
    if (duration <= 120) return "#eab308";
    if (duration <= 180) return "#f97316";

    return "#dc2626";
}

function formatDuration(minutes) {
    const total = Math.round(minutes);
    const hours = Math.floor(total / 60);
    const remaining = total % 60;

    if (hours === 0) {
        return `${remaining} min`;
    }

    if (remaining === 0) {
        return `${hours} h`;
    }

    return `${hours} h ${remaining} min`;
}

function createPopup(city) {
    const popup = document.createElement("div");

    const name = document.createElement("div");
    name.className = "popup-name";
    name.textContent = city.municipality;

    const duration = document.createElement("div");
    duration.className = "popup-duration";
    duration.textContent = formatDuration(city.duration_minutes);

    const station = document.createElement("div");
    station.className = "popup-station";
    station.textContent = `Station: ${city.station_name}`;

    popup.append(name, duration, station);

    return popup;
}

function updateMap() {
    const maxDuration = Number(slider.value);

    durationValue.textContent = formatDuration(maxDuration);

    destinationLayer.clearLayers();

    const accessible = destinations.filter(
        city => city.duration_minutes <= maxDuration
    );

    count.textContent = accessible.length;

    accessible.forEach(city => {
        L.circleMarker(
            [city.stop_lat, city.stop_lon],
            {
                radius: 7,
                color: "#ffffff",
                weight: 1.5,
                fillColor: getColor(city.duration_minutes),
                fillOpacity: 0.9
            }
        )
        .bindPopup(createPopup(city))
        .addTo(destinationLayer);
    });
}

const bounds = L.latLngBounds([origin]);

destinations.forEach(city => {
    bounds.extend([city.stop_lat, city.stop_lon]);
});

if (destinations.length > 0) {
    map.fitBounds(bounds, {
        padding: [40, 40]
    });
}

slider.addEventListener("input", updateMap);

updateMap();