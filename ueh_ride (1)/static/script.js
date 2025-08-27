const btn = document.getElementById("btn");
const info = document.getElementById("info");

// Khởi tạo map
const map = L.map("map").setView([10.77, 106.69], 13);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
}).addTo(map);

let routeLine = null;

btn.addEventListener("click", () => {
  const start = document.getElementById("start").value;
  const end = document.getElementById("end").value;

  fetch("/route", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ start, end })
  })
    .then(res => res.json())
    .then(data => {
      if (data.error) {
        info.innerHTML = `<p style="color:red">${data.error}</p>`;
      } else {
        info.innerHTML = `Distance: ${data.distance} km | Price: ${data.price} VND`;

        // Vẽ route demo (line giữa 2 điểm)
        if (routeLine) map.removeLayer(routeLine);
        routeLine = L.polyline([
          [places[start-1].lat, places[start-1].lng],
          [places[end-1].lat, places[end-1].lng]
        ], { color: "blue" }).addTo(map);

        map.fitBounds(routeLine.getBounds());
      }
    });
});
