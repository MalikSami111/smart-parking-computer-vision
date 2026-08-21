let usageChart = null;

async function fetchJSON(url) {
    const res = await fetch(url);
    return res.json();
}

function renderStatus(data) {
    const { summary, slots } = data;

    document.getElementById("stat-total").textContent = summary.total;
    document.getElementById("stat-occupied").textContent = summary.occupied;
    document.getElementById("stat-available").textContent = summary.available;

    const rate = summary.total > 0 ? Math.round((summary.occupied / summary.total) * 100) : 0;
    document.getElementById("stat-rate").textContent = rate + "%";

    const banner = document.getElementById("status-banner");
    if (summary.available > 0) {
        banner.textContent = "PARKING AVAILABLE";
        banner.className = "status-banner available";
    } else {
        banner.textContent = "PARKING FULL";
        banner.className = "status-banner full";
    }

    const grid = document.getElementById("slot-grid");
    grid.innerHTML = "";
    slots.forEach(slot => {
        const cell = document.createElement("div");
        const cls = slot.status === "Occupied" ? "occupied" : "available";
        cell.className = "slot-cell " + cls;
        cell.textContent = String(slot.slot_number).padStart(2, "0");
        grid.appendChild(cell);
    });
}

function renderHistory(rows) {
    const list = document.getElementById("history-list");
    list.innerHTML = "";
    if (rows.length === 0) {
        list.innerHTML = '<div class="history-row">No activity yet.</div>';
        return;
    }
    rows.forEach(row => {
        const div = document.createElement("div");
        div.className = "history-row";
        const statusClass = row.status === "Occupied" ? "occupied" : "available";
        div.innerHTML = `
            <span class="slot-tag">Slot ${String(row.slot_number).padStart(2, "0")}</span>
            <span class="status ${statusClass}">${row.status}</span>
            <span>${row.timestamp}</span>
        `;
        list.appendChild(div);
    });
}

function renderChart(rows) {
    const labels = rows.map(r => r.hour_bucket.split(" ")[1]);
    const values = rows.map(r => r.occupied_events);

    const ctx = document.getElementById("usageChart").getContext("2d");

    if (usageChart) {
        usageChart.data.labels = labels;
        usageChart.data.datasets[0].data = values;
        usageChart.update();
        return;
    }

    usageChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels,
            datasets: [{
                label: "Occupied events",
                data: values,
                backgroundColor: "#3b82f6",
                borderRadius: 4,
            }]
        },
        options: {
            responsive: true,
            plugins: { legend: { display: false } },
            scales: {
                x: { ticks: { color: "#8a90a2" }, grid: { display: false } },
                y: { ticks: { color: "#8a90a2" }, grid: { color: "#2a2f3a" }, beginAtZero: true }
            }
        }
    });
}

async function refreshAll() {
    try {
        const [status, chartData, history] = await Promise.all([
            fetchJSON("/api/status"),
            fetchJSON("/api/chart-data"),
            fetchJSON("/api/history"),
        ]);
        renderStatus(status);
        renderChart(chartData);
        renderHistory(history);
    } catch (err) {
        console.error("Dashboard refresh failed:", err);
    }
}

refreshAll();
setInterval(refreshAll, REFRESH_MS);
