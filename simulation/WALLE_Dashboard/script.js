"use strict";
/* ===== 1. Constants and central state ===== */
const $ = id => document.getElementById(id);
const CLASSES = [{ name: "Pothole", color: "#ef4444" }, { name: "Manhole", color: "#00d4ff" }];
const ACTIONS = {
  moving_forward: "Moving forward", slowing_down: "Slowing down", stopped: "Stopped",
  avoiding_pothole: "Avoiding pothole", turning_left: "Turning left", turning_right: "Turning right"
};
const DEFAULTS = { threshold: 0.25, showBoxes: true, showLabels: true, interval: "4", theme: "dark", wsUrl: "ws://localhost:8765" };
const PAGE_SIZE = 8;

const state = {
  detections: [],          // every section reads from this list
  boxes: [],               // boxes on the current frame
  demo: "idle",            // idle | running | paused
  connected: false,
  socket: null,
  vehicle: { speed: 0, angle: 0, action: "stopped", x: 0, y: 0 },
  seconds: 0, ticks: 0, nextId: 1, page: 1, log: [],
  userImage: null,
  settings: loadSettings()
};

/* ===== 2. Small helpers ===== */
function loadSettings() {
  try { return { ...DEFAULTS, ...JSON.parse(localStorage.getItem("walle")) }; }
  catch { return { ...DEFAULTS }; }
}
function saveSettings() {
  try { localStorage.setItem("walle", JSON.stringify(state.settings)); }
  catch { toast("Could not save settings in this browser"); }
}
const percent = n => (n * 100).toFixed(1) + "%";
const time = iso => new Date(iso).toLocaleTimeString("en-GB");
const count = classId => state.detections.filter(d => d.class_id === classId).length;
const average = list => list.length ? list.reduce((sum, d) => sum + d.confidence, 0) / list.length : null;
const show = value => value === null ? "—" : percent(value);
const escapeHtml = text => String(text).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const definitions = pairs => pairs.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("");

let toastTimer;
function toast(message) {
  $("toast").textContent = message;
  $("toast").classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => $("toast").classList.remove("show"), 2500);
}
function addLog(message) {
  state.log.unshift(`${new Date().toLocaleTimeString("en-GB")} – ${message}`);
  state.log.length = Math.min(state.log.length, 40);
  $("log").innerHTML = state.log.map(m => `<li>${escapeHtml(m)}</li>`).join("");
}

/* ===== 3. Receiving data (demo and backend both use this) ===== */
function receiveDetection(data) {
  const classId = Number(data?.class_id);
  const confidence = Number(data?.confidence);
  const box = data?.bbox;
  if (!CLASSES[classId] || !(confidence >= 0 && confidence <= 1) || !box) return toast("Invalid detection ignored");
  if (confidence < state.settings.threshold) return;
  const id = String(data.id);
  if (state.detections.some(d => d.id === id)) return;   // same tracked object: count once

  const v = data.vehicle || {};
  const detection = {
    id, class_id: classId, confidence, bbox: box,
    timestamp: isNaN(Date.parse(data.timestamp)) ? new Date().toISOString() : data.timestamp,
    action: ACTIONS[v.action] ? v.action : "moving_forward",
    speed: Number(v.speed_kmh) || 0, x: Number(v.position_x) || 0, y: Number(v.position_y) || 0,
    image: data.image || null
  };
  state.detections.push(detection);
  addLog(`${id}: ${CLASSES[classId].name} ${percent(confidence)}`);
  updateVehicleStatus(v);
  updateDashboard();
}

function updateVehicleStatus(v = {}) {
  const car = state.vehicle;
  if (ACTIONS[v.action]) car.action = v.action;
  const fields = { speed_kmh: "speed", steering_angle: "angle", position_x: "x", position_y: "y" };
  for (const [from, to] of Object.entries(fields)) if (Number.isFinite(v[from])) car[to] = v[from];
  renderTelemetry();
}

/* ===== 4. Rendering ===== */
function vehicleState() {
  if (state.demo === "idle" && !state.connected) return "Offline";
  if (state.demo === "paused" || state.vehicle.action === "stopped") return "Stopped";
  return state.vehicle.action === "avoiding_pothole" ? "Avoiding obstacle" : "Moving";
}

function renderKpis() {
  const cards = [
    ["◎", "Total Detections", state.detections.length, "Recorded events", "var(--indigo)"],
    ["●", "Potholes Detected", count(0), "Pothole events", "var(--red)"],
    ["◉", "Manholes Detected", count(1), "Manhole events", "var(--cyan)"],
    ["%", "Average Confidence", show(average(state.detections)), "All recorded events", "var(--green)"],
    ["▶", "Vehicle Status", vehicleState(), "Simulated vehicle", "var(--amber)"],
    ["⚙", "System Status", state.connected ? "Live" : "Demo", state.connected ? "Backend connected" : "No backend connected", "var(--indigo)"]
  ];
  $("kpis").innerHTML = cards.map(([icon, title, value, text, color]) =>
    `<div class="card kpi" style="--c:${color}"><span>${icon}</span> ${title}<strong>${value}</strong><small class="muted">${text}</small></div>`).join("");
}

function renderTelemetry() {
  const car = state.vehicle;
  const steering = car.angle < 0 ? "Left" : car.angle > 0 ? "Right" : "Straight";
  const minutes = String(Math.floor(state.seconds / 60)).padStart(2, "0");
  const last = state.detections.at(-1);
  $("telemetry").innerHTML = definitions([
    ["Vehicle state", vehicleState()], ["Simulation status", state.demo],
    ["Connection", state.connected ? "Connected" : "Not connected (demo)"],
    ["Speed", car.speed.toFixed(1) + " km/h"], ["Steering", `${steering} (${car.angle}°)`],
    ["Current action", ACTIONS[car.action]],
    ["Latest hazard", last ? `${CLASSES[last.class_id].name} ${percent(last.confidence)}` : "None"],
    ["Session time", `${minutes}:${String(state.seconds % 60).padStart(2, "0")}`],
    ["Position X", car.x.toFixed(1)], ["Position Y", car.y.toFixed(1)]
  ]);
}

function filteredList() {
  const text = $("search").value.toLowerCase(), cls = $("classFilter").value, sort = $("sort").value;
  const list = state.detections.filter(d =>
    `${d.id} ${ACTIONS[d.action]}`.toLowerCase().includes(text) &&
    (cls === "all" || d.class_id === Number(cls)) && d.confidence >= Number($("confFilter").value));
  const byTime = (a, b) => Date.parse(a.timestamp) - Date.parse(b.timestamp);
  const byConf = (a, b) => a.confidence - b.confidence;
  return list.sort({ old: byTime, new: (a, b) => byTime(b, a), low: byConf, high: (a, b) => byConf(b, a) }[sort]);
}

function renderHistory() {
  const list = filteredList();
  const pages = Math.max(1, Math.ceil(list.length / PAGE_SIZE));
  state.page = Math.min(state.page, pages);
  const start = (state.page - 1) * PAGE_SIZE;
  $("rows").innerHTML = list.slice(start, start + PAGE_SIZE).map(d =>
    `<tr><td>${escapeHtml(d.id)}</td><td>${time(d.timestamp)}</td><td style="color:${CLASSES[d.class_id].color}">${CLASSES[d.class_id].name}</td>
     <td>${percent(d.confidence)}</td><td>${d.x.toFixed(1)}</td><td>${d.y.toFixed(1)}</td><td>${ACTIONS[d.action]}</td>
     <td><button data-id="${escapeHtml(d.id)}">View details</button></td></tr>`).join("");
  $("empty").hidden = list.length > 0;
  $("pageInfo").textContent = `Page ${state.page} of ${pages}`;
  $("prev").disabled = state.page === 1;
  $("next").disabled = state.page === pages;
}

/* All charts are SVG, calculated from state.detections */
function updateCharts() {
  const total = state.detections.length, counts = [count(0), count(1)];
  const svg = body => `<svg class="chart" viewBox="0 0 300 160" role="img">${body}</svg>`;
  const none = `<p class="muted">No data yet.</p>`;

  const share = total ? counts[0] / total * 100 : 0;
  const ring = (color, dash) => `<circle cx="80" cy="80" r="55" fill="none" stroke="${color}" stroke-width="24" pathLength="100" stroke-dasharray="${dash} 100" transform="rotate(-90 80 80)"/>`;
  $("donut").innerHTML = total ? svg(ring(CLASSES[1].color, 100) + ring(CLASSES[0].color, share) +
    CLASSES.map((c, i) => `<text x="160" y="${70 + i * 24}" style="fill:${c.color}">${c.name}: ${percent(counts[i] / total)}</text>`).join("")) : none;

  const max = Math.max(1, ...counts);
  $("bars").innerHTML = total ? svg(CLASSES.map((c, i) => {
    const h = counts[i] / max * 110, x = 60 + i * 120;
    return `<rect x="${x}" y="${135 - h}" width="60" height="${h}" fill="${c.color}"/><text x="${x}" y="153">${c.name}: ${counts[i]}</text>`;
  }).join("")) : none;

  const points = state.detections.map((d, i) => `${30 + (total > 1 ? i / (total - 1) : 1) * 250},${130 - (i + 1) / total * 110}`);
  $("line").innerHTML = total ? svg(`<polyline points="30,130 ${points.join(" ")}" fill="none" stroke="#6366f1" stroke-width="3"/>
    <text x="4" y="24">${total}</text><text x="30" y="152">${time(state.detections[0].timestamp)}</text><text x="230" y="152">${time(state.detections.at(-1).timestamp)}</text>`) : none;

  const values = state.detections.map(d => d.confidence);
  $("confStats").innerHTML = definitions([
    ["Average", show(average(state.detections))],
    ["Highest", show(total ? Math.max(...values) : null)],
    ["Lowest", show(total ? Math.min(...values) : null)],
    ...CLASSES.map((c, i) => [`${c.name} average`, show(average(state.detections.filter(d => d.class_id === i)))])
  ]);
}

function updateDashboard() {
  renderKpis(); renderHistory(); updateCharts(); renderTelemetry(); renderBoxes();
  const d = state.detections.at(-1);
  $("latest").textContent = d ? `${d.id}: ${CLASSES[d.class_id].name}, ${percent(d.confidence)}, ${time(d.timestamp)}` : "None yet. Open Live Detection and press Start Demo.";
  document.querySelectorAll("[data-do]").forEach(button => {
    const action = button.dataset.do;
    button.disabled = (action === "start" && (state.demo !== "idle" || state.connected)) ||
      (action === "pause" && state.demo !== "running") || (action === "resume" && state.demo !== "paused") ||
      (action === "stop" && state.demo === "idle");
  });
}

/* ===== 5. Camera drawing ===== */
function drawScene() {
  const ctx = $("camera").getContext("2d");
  if (state.userImage) {              // cover the 16:9 frame without stretching
    const img = state.userImage, scale = Math.max(1280 / img.width, 720 / img.height);
    ctx.drawImage(img, (1280 - img.width * scale) / 2, (720 - img.height * scale) / 2, img.width * scale, img.height * scale);
    return;
  }
  const shape = (color, ...p) => {
    ctx.fillStyle = color; ctx.beginPath(); ctx.moveTo(p[0], p[1]);
    for (let i = 2; i < p.length; i += 2) ctx.lineTo(p[i], p[i + 1]);
    ctx.fill();
  };
  ctx.fillStyle = "#53698a"; ctx.fillRect(0, 0, 1280, 280);
  ctx.fillStyle = "#35432f"; ctx.fillRect(0, 280, 1280, 440);
  shape("#3b3f46", 560, 280, 720, 280, 1280, 720, 0, 720);
  for (let y = 300, h = 20; y < 720; y += h * 2, h *= 1.4) shape("#e8e4cf", 638, y, 642, y, 640 + h / 8, y + h, 640 - h / 8, y + h);
  state.boxes.forEach(({ class_id, bbox: b }) => {
    const x = b.x_center * 1280, y = b.y_center * 720, rx = b.width * 570, ry = b.height * 290;
    ctx.fillStyle = class_id === 0 ? "#111318" : "#777d86";
    ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#20242b"; ctx.lineWidth = 6; ctx.stroke();
    if (class_id === 1) for (let k = -1; k <= 1; k++) { ctx.beginPath(); ctx.moveTo(x - rx * 0.7, y + k * ry * 0.4); ctx.lineTo(x + rx * 0.7, y + k * ry * 0.4); ctx.stroke(); }
  });
}

function renderBoxes() {
  const s = state.settings;
  $("boxes").innerHTML = !s.showBoxes ? "" : state.boxes.filter(d => CLASSES[d.class_id] && d.confidence >= s.threshold).map(d => {
    const b = d.bbox, c = CLASSES[d.class_id];
    return `<div class="box" style="--c:${c.color};left:${(b.x_center - b.width / 2) * 100}%;top:${(b.y_center - b.height / 2) * 100}%;width:${b.width * 100}%;height:${b.height * 100}%">
      <b>${state.connected ? "" : "SIM "}${c.name}${s.showLabels ? " " + percent(d.confidence) : ""}</b></div>`;
  }).join("");
}

/* ===== 6. Demo simulation ===== */
const random = (min, max) => min + Math.random() * (max - min);

function demoDetection() {
  const classId = Math.random() < 0.6 ? 0 : 1;
  const options = classId === 0 ? ["slowing_down", "avoiding_pothole", "turning_left", "turning_right", "stopped"] : ["moving_forward", "slowing_down"];
  const action = options[Math.floor(random(0, options.length))];
  const event = {
    id: "DET-" + String(state.nextId++).padStart(3, "0"), timestamp: new Date().toISOString(),
    class_id: classId, confidence: random(0.62, 0.98),
    bbox: { x_center: random(0.38, 0.62), y_center: random(0.6, 0.82), width: random(0.12, 0.2), height: random(0.08, 0.13) },
    vehicle: {
      action, speed_kmh: action === "stopped" ? 0 : action === "moving_forward" ? random(12, 18) : random(4, 9),
      steering_angle: action === "turning_left" ? -20 : action === "turning_right" ? 20 : action === "avoiding_pothole" ? 15 : 0,
      position_x: state.vehicle.x, position_y: state.vehicle.y
    }
  };
  state.boxes = [event];
  drawScene();
  const thumb = document.createElement("canvas");   // small snapshot for the details window
  thumb.width = 320; thumb.height = 180;
  thumb.getContext("2d").drawImage($("camera"), 0, 0, 320, 180);
  event.image = thumb.toDataURL("image/jpeg", 0.7);
  $("frameTime").textContent = time(event.timestamp);
  receiveDetection(event);
  renderBoxes();
}

function startDemo() {
  if (state.connected) return toast("Disconnect the backend first");
  state.demo = "running";
  demoDetection();
  setStatus("Demo mode (simulated)", "");
}
function pauseDemo() { state.demo = "paused"; state.vehicle.speed = 0; setStatus("Demo paused", "Paused"); }
function resumeDemo() { state.demo = "running"; setStatus("Demo mode (simulated)", ""); }
function stopDemo() {
  state.demo = "idle"; state.boxes = [];
  Object.assign(state.vehicle, { speed: 0, angle: 0, action: "stopped" });
  drawScene(); setStatus("Idle", "Press Start Demo to begin");
}
function resetSession() {
  stopDemo(); clearHistory();
  Object.assign(state.vehicle, { x: 0, y: 0 });
  state.seconds = state.ticks = 0; state.log = []; addLog("Session reset"); updateDashboard();
}
function clearHistory() { state.detections = []; state.nextId = 1; state.page = 1; updateDashboard(); }

function setStatus(tag, message) {
  $("liveTag").textContent = tag; $("camMsg").textContent = message;
  addLog(tag); updateDashboard();
}

// One clock drives the session time, the vehicle position and new demo events
setInterval(() => {
  $("clock").textContent = new Date().toLocaleString("en-GB");
  if (state.demo !== "running") return;
  state.seconds++;
  state.vehicle.y += state.vehicle.speed / 3.6;
  state.vehicle.x += state.vehicle.angle / 100;
  if (++state.ticks % Number(state.settings.interval) === 0) demoDetection();
  else renderTelemetry();
}, 1000);

/* ===== 7. Backend (WebSocket) ===== */
function setConnected(connected) {
  state.connected = connected;
  $("connBadge").textContent = connected ? "Backend: connected" : "Backend: not connected";
  $("connBadge").className = "badge" + (connected ? " ok" : "");
  $("modeBadge").textContent = connected ? "LIVE MODE" : "DEMO MODE";
  $("model").textContent = connected ? "Backend connected" : "Not connected";
  $("liveTag").textContent = connected ? "Waiting for frames" : "Idle";
  $("connectBtn").disabled = connected;
  $("disconnectBtn").disabled = !connected;
  updateDashboard();
}

function connectBackend() {
  if (state.socket) return;
  try { state.socket = new WebSocket(state.settings.wsUrl); }
  catch { return toast("Invalid WebSocket address"); }
  $("connBadge").textContent = "Connecting…";
  $("connectBtn").disabled = true;
  $("disconnectBtn").disabled = false;
  let lastFrame = 0;
  state.socket.onopen = () => { stopDemo(); setConnected(true); $("camMsg").textContent = "Waiting for frames"; };
  state.socket.onerror = () => toast("Connection failed. Is the backend running?");
  state.socket.onclose = () => { state.socket = null; state.boxes = []; setConnected(false); drawScene(); renderBoxes(); };
  state.socket.onmessage = event => {
    let message;
    try { message = JSON.parse(event.data); } catch { return toast("Backend sent invalid JSON"); }
    if (message.type === "telemetry") { updateVehicleStatus(message.vehicle); return renderKpis(); }
    if (message.type !== "frame") return receiveDetection(message);
    const frame = new Image();
    frame.onload = () => {
      state.boxes = (message.detections || []).filter(d => d.bbox);
      $("camera").getContext("2d").drawImage(frame, 0, 0, 1280, 720);   // send 16:9 frames
      const now = performance.now();
      if (lastFrame) $("fps").textContent = (1000 / (now - lastFrame)).toFixed(1);
      lastFrame = now;
      $("frameTime").textContent = new Date().toLocaleTimeString("en-GB");
      $("liveTag").textContent = "● LIVE"; $("camMsg").textContent = "";
      state.boxes.forEach(d => receiveDetection({ ...d, image: message.image }));
      renderBoxes();
    };
    frame.src = message.image;
  };
}
function disconnectBackend() { state.socket?.close(); }

/* ===== 8. Export, dialogs, settings, navigation ===== */
function exportCSV() {
  const list = filteredList();
  if (!list.length) return toast("Nothing to export");
  const safe = value => `"${String(value).replace(/^[=+\-@](?!\d)/, "'$&").replace(/"/g, '""')}"`;
  const rows = [["ID", "Timestamp", "Class", "Confidence", "Position X", "Position Y", "Action", "Speed km/h"],
    ...list.map(d => [d.id, d.timestamp, CLASSES[d.class_id].name, percent(d.confidence), d.x.toFixed(1), d.y.toFixed(1), ACTIONS[d.action], d.speed.toFixed(1)])];
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([rows.map(r => r.map(safe).join(",")).join("\n")], { type: "text/csv" }));
  link.download = "walle_detections.csv";
  link.click();
  URL.revokeObjectURL(link.href);
}

function openDialog(html, onConfirm) {
  $("modalBody").innerHTML = html;
  $("okBtn").hidden = !onConfirm;
  $("modal").returnValue = "";
  $("modal").onclose = () => { if ($("modal").returnValue === "ok") onConfirm?.(); };
  $("modal").showModal();
}

function showDetails(id) {
  const d = state.detections.find(item => item.id === id);
  if (!d) return;
  const image = String(d.image || "").startsWith("data:image/") ? `<img src="${escapeHtml(d.image)}" alt="Detection frame">` : `<p class="muted">No image available.</p>`;
  openDialog(`<h2>${escapeHtml(d.id)}</h2>${image}<dl>${definitions([
    ["Class", `${d.class_id} – ${CLASSES[d.class_id].name}`], ["Confidence", percent(d.confidence)],
    ["Time", new Date(d.timestamp).toLocaleString("en-GB")], ["Action", ACTIONS[d.action]], ["Speed", d.speed.toFixed(1) + " km/h"],
    ["Position", `${d.x.toFixed(1)}, ${d.y.toFixed(1)}`],
    ["Box (normalized)", ["x_center", "y_center", "width", "height"].map(k => Number(d.bbox[k]).toFixed(2)).join(", ")]
  ])}</dl>`);
}

function applySettings() {
  const s = state.settings;
  for (const key of Object.keys(DEFAULTS)) {
    if (typeof DEFAULTS[key] === "boolean") $(key).checked = s[key];
    else $(key).value = s[key];
  }
  $("thValue").textContent = Math.round(s.threshold * 100) + "%";
  document.documentElement.dataset.theme = s.theme;
  renderBoxes();
}

const PAGES = {   // page id: [title, icon path]
  overview: ["Overview", "M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z"],
  live: ["Live Detection", "M3 6h13v12H3zM16 10l5-3v10l-5-3"],
  history: ["Detection History", "M4 6h16M4 12h16M4 18h16"],
  analytics: ["Analytics", "M4 20V10M12 20V4M20 20v-7"],
  simulation: ["Simulation Status", "M3 16v-4l3-5h12l3 5v4zM7 16v3M17 16v3"],
  settings: ["Settings", "M4 7h10M18 7h2M4 17h2M10 17h10M16 4v6M8 14v6"]
};

function showPage() {
  const id = PAGES[location.hash.slice(1)] ? location.hash.slice(1) : "overview";
  document.querySelectorAll(".page").forEach(p => p.classList.toggle("active", p.id === id));
  document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("active", a.hash === "#" + id));
  $("pageTitle").textContent = PAGES[id][0];
  $("sidebar").classList.remove("open");
}

/* ===== 9. Event listeners and start-up ===== */
$("nav").innerHTML = Object.entries(PAGES).map(([id, [title, path]]) =>
  `<a href="#${id}" title="${title}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg>${title}</a>`).join("");
window.addEventListener("hashchange", showPage);

const demoActions = { start: startDemo, pause: pauseDemo, resume: resumeDemo, stop: stopDemo, reset: resetSession };
document.querySelectorAll("[data-do]").forEach(b => b.addEventListener("click", () => demoActions[b.dataset.do]()));

$("menuBtn").addEventListener("click", () => $("sidebar").classList.toggle("open"));
$("fullBtn").addEventListener("click", () => {
  const request = $("viewport").requestFullscreen?.();
  if (request) request.catch(() => toast("Fullscreen was blocked")); else toast("Fullscreen is not supported here");
});
$("imageInput").addEventListener("change", e => {
  const file = e.target.files[0];
  if (!file) return;
  toast("Loading image…");
  const img = new Image();
  img.onload = () => { state.userImage = img; drawScene(); toast("Image loaded. Boxes are simulated."); };
  img.onerror = () => toast("That file is not a readable image");
  img.src = URL.createObjectURL(file);
});

["search", "classFilter", "confFilter", "sort"].forEach(id => $(id).addEventListener("input", () => { state.page = 1; renderHistory(); }));
$("prev").addEventListener("click", () => { state.page--; renderHistory(); });
$("next").addEventListener("click", () => { state.page++; renderHistory(); });
$("rows").addEventListener("click", e => { if (e.target.dataset.id) showDetails(e.target.dataset.id); });
$("csvBtn").addEventListener("click", exportCSV);

Object.keys(DEFAULTS).forEach(key => $(key).addEventListener("change", e => {
  const input = e.target;
  state.settings[key] = input.type === "checkbox" ? input.checked : input.type === "range" ? Number(input.value) : input.value;
  saveSettings(); applySettings(); toast("Setting saved");
}));
$("connectBtn").addEventListener("click", connectBackend);
$("disconnectBtn").addEventListener("click", disconnectBackend);
$("clearBtn").addEventListener("click", () => openDialog("<h2>Clear detection history?</h2><p>This cannot be undone.</p>", () => { clearHistory(); toast("History cleared"); }));
$("resetBtn").addEventListener("click", () => { state.settings = { ...DEFAULTS }; saveSettings(); applySettings(); toast("Settings reset"); });

applySettings();
drawScene();
setConnected(false);
showPage();
