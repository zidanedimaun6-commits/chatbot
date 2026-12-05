const $ = (id) => document.getElementById(id);
const tg = window.Telegram?.WebApp;
if (tg) { tg.ready(); tg.expand(); }

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || "Request failed");
  return data;
}

function showSignal(data) {
  $("signal").textContent = data.signal;
  $("pattern").textContent = data.pattern;
  $("price").textContent = Number(data.price).toFixed(5);
  $("candleTime").textContent = data.candle_time;
  $("timeframe").textContent = data.timeframe;
  const card = $("signalCard");
  card.className = "signal-card " + data.signal.toLowerCase();
}

async function scan() {
  const button = $("scanBtn");
  button.disabled = true;
  $("scanStatus").textContent = "Requesting market data…";
  try {
    const data = await api("/api/scan", {
      method: "POST",
      body: JSON.stringify({ symbol: $("pair").value })
    });
    showSignal(data);
    $("scanStatus").textContent = data.message;
    await refreshAll();
  } catch (error) {
    $("scanStatus").textContent = "Could not scan: " + error.message;
  } finally {
    button.disabled = false;
  }
}

async function loadStats() {
  const s = await api("/api/stats");
  $("total").textContent = s.total_signals;
  $("buy").textContent = s.buy;
  $("sell").textContent = s.sell;
  $("wait").textContent = s.wait;
  $("wins").textContent = s.wins;
  $("losses").textContent = s.losses;
  $("pending").textContent = s.pending;
  $("winRate").textContent = s.win_rate === null ? "Not available" : s.win_rate + "%";
  $("timeframe").textContent = s.timeframe;
  $("statsNote").textContent = s.note;
}

async function loadHistory() {
  const data = await api("/api/history?limit=30");
  const body = $("history");
  if (!data.items.length) {
    body.innerHTML = '<tr><td colspan="4" class="empty-cell">No saved signals yet.</td></tr>';
    return;
  }
  body.innerHTML = "";
  for (const item of data.items) {
    const tr = document.createElement("tr");
    const values = [item.Pair || "", item.Signal || "", item.Pattern || "", item.Outcome || ""];
    values.forEach((value, index) => {
      const td = document.createElement("td");
      if (index === 1) {
        const pill = document.createElement("span");
        pill.className = "pill " + value;
        pill.textContent = value;
        td.appendChild(pill);
      } else {
        td.textContent = value;
      }
      tr.appendChild(td);
    });
    body.appendChild(tr);
  }
}

async function refreshAll() {
  try {
    await Promise.all([loadStats(), loadHistory()]);
  } catch (error) {
    $("scanStatus").textContent = "API connection error: " + error.message;
  }
}

$("scanBtn").addEventListener("click", scan);
$("refreshBtn").addEventListener("click", refreshAll);
refreshAll();
