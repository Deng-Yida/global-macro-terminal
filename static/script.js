document.addEventListener("DOMContentLoaded", function () {

  // --------------------
  // INIT MAP
  // --------------------
  const map = L.map('map').setView([20, 0], 2);

  map.setMaxBounds([[-85, -180], [85, 180]]);

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    noWrap: true,
    attribution: '&copy; OpenStreetMap'
  }).addTo(map);

  // marker layer (prevents duplicates)
  const markersLayer = L.layerGroup().addTo(map);

  let selectedMarker = null;

  // --------------------
  // SAFE PANEL UPDATE
  // --------------------
  function updatePanel(name, gdp, inflation, interest) {
    document.getElementById("countryName").innerText = name;

    document.getElementById("gdp").innerText =
      gdp ? Number(gdp).toLocaleString() : "N/A";

    document.getElementById("inflation").innerText =
      inflation ?? "N/A";

    document.getElementById("interest").innerText =
      interest ?? "N/A";
  }

  // --------------------
  // CHART
  // --------------------
  function renderChart(years, values) {

    Plotly.newPlot("gdpChart", [{
      x: years || [],
      y: values || [],
      mode: "lines+markers",
      line: { color: "#60a5fa" }
    }], {
      paper_bgcolor: "#111827",
      plot_bgcolor: "#111827",
      font: { color: "#e5e7eb" },
      margin: { t: 10 }
    });
  }

  // --------------------
  // LOAD MACRO DATA
  // --------------------
  async function loadData() {

    const res = await fetch("/api/macro");
    const data = await res.json();

    markersLayer.clearLayers();

    data.forEach(country => {

      const marker = L.marker(country.lat).addTo(markersLayer);

      marker.on("click", () => {

        if (selectedMarker) selectedMarker.setOpacity(0.7);
        selectedMarker = marker;
        marker.setOpacity(1);

        updatePanel(
          country.name,
          country.gdp,
          country.inflation + "%",
          country.interest + "%"
        );

        renderChart(country.years, country.values);

        map.setView(country.lat, 3);
      });

    });
  }

  // --------------------
  // LOAD BTC (SAFE)
  // --------------------
  async function loadBTC() {

    try {
      const res = await fetch("/api/commodities");
      const data = await res.json();

      const btcEl = document.getElementById("btcPrice");

      const btc = data.btc;

      if (btc !== null && btc !== undefined) {
        btcEl.innerText = "$" + Number(btc).toLocaleString();
        btcEl.style.color = "#22c55e";
      } else {
        btcEl.innerText = "Loading...";
        btcEl.style.color = "#94a3b8";
      }

    } catch (err) {
      document.getElementById("btcPrice").innerText = "Error";
    }
  }

  // --------------------
  // INIT
  // --------------------
  loadData();
  loadBTC();

  // optional live update
  setInterval(loadBTC, 15000);

});