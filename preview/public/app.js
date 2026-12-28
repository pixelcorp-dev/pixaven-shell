/* Pixelated Heaven (pixaven shell) live preview client.
   Fetches /api/state, paints the theme into CSS variables and rebuilds the
   bar, dock, launcher (sidebar + search + one app column) and fastfetch.
   Reloads on Server-Sent Events and also polls /api/state as a fallback. */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

const svg = (inner) =>
  `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${inner}</svg>`;

const ICONS = {
  launch: svg('<rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/>'),
  cpu: svg('<rect x="6.5" y="6.5" width="11" height="11" rx="2"/><rect x="10" y="10" width="4" height="4" rx="1"/><path d="M9 3v2.5M15 3v2.5M9 18.5V21M15 18.5V21M3 9h2.5M3 15h2.5M18.5 9H21M18.5 15H21"/>'),
  memory: svg('<rect x="2.5" y="7" width="19" height="10" rx="2"/><path d="M6.5 10.5v3M10 10.5v3M13.5 10.5v3M17 10.5v3M6 17v2M10 17v2M14 17v2M18 17v2"/>'),
  wifi: svg('<path d="M2.5 9a15 15 0 0 1 19 0"/><path d="M5.8 12.4a10 10 0 0 1 12.4 0"/><path d="M9 15.7a5 5 0 0 1 6 0"/><circle cx="12" cy="19" r="1" fill="currentColor" stroke="none"/>'),
  audio: svg('<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4.5 4.5 0 0 1 0 6"/><path d="M18 6.5a8 8 0 0 1 0 11"/>'),
  battery: svg('<rect x="2.5" y="8" width="17" height="8" rx="2.2"/><rect x="5" y="10.5" width="9" height="3" rx="0.8" fill="currentColor" stroke="none"/><path d="M22 10.5v3"/>'),
  bluetooth: svg('<path d="M7 7l10 10-5 4V3l5 4L7 17"/>'),
  grid: svg('<g fill="currentColor" stroke="none"><circle cx="5" cy="5" r="1.7"/><circle cx="12" cy="5" r="1.7"/><circle cx="19" cy="5" r="1.7"/><circle cx="5" cy="12" r="1.7"/><circle cx="12" cy="12" r="1.7"/><circle cx="19" cy="12" r="1.7"/><circle cx="5" cy="19" r="1.7"/><circle cx="12" cy="19" r="1.7"/><circle cx="19" cy="19" r="1.7"/></g>'),
  power: svg('<path d="M12 3.5v8"/><path d="M7.2 6.6a7.2 7.2 0 1 0 9.6 0"/>'),
  terminal: svg('<path d="M4 17l6-5-6-5"/><path d="M12 19h8"/>'),
  folder: svg('<path d="M3 7.5A2.5 2.5 0 0 1 5.5 5h3.7l2 2h7.3A2.5 2.5 0 0 1 21 9.5v7A2.5 2.5 0 0 1 18.5 19h-13A2.5 2.5 0 0 1 3 16.5z"/>'),
};

/* Real app icons: brand glyph paths from Simple Icons (CC0) in icons.js,
   drawn as a white glyph on a rounded tile in the brand color. */
const APPS = [
  { name: "Firefox", sub: "Web browser", icon: "firefox", color: "#ff7139", pinned: true },
  { name: "Terminal", sub: "kitty · fish", icon: "gnometerminal", color: "#3f3a63", pinned: true },
  { name: "Files", sub: "Thunar · file manager", icon: "folder", color: "#6b8fd6", pinned: true, stroke: true },
  { name: "VSCodium", sub: "Code editor", icon: "vscodium", color: "#2f80ed" },
  { name: "Obsidian", sub: "Notes", icon: "obsidian", color: "#7c3aed" },
  { name: "Spotify", sub: "Music", icon: "spotify", color: "#1db954" },
  { name: "Telegram", sub: "Chat", icon: "telegram", color: "#26a5e4" },
  { name: "Discord", sub: "Voice + chat", icon: "discord", color: "#5865f2" },
  { name: "Steam", sub: "Games", icon: "steam", color: "#2a475e" },
  { name: "mpv", sub: "Video player", icon: "mpv", color: "#691f69" },
  { name: "Neovim", sub: "Editor", icon: "neovim", color: "#57a143" },
  { name: "Signal", sub: "Messages", icon: "signal", color: "#3a76f0" },
];

const SWATCH_KEYS = ["accent", "accent2", "sky", "teal", "green", "yellow", "peach", "pink", "red", "text"];

const state = { theme: null, waybar: null, stamp: null, startedAt: Date.now(), quick: null };
let statRefs = { cpu: null, memory: null };
const stats = { cpu: 12, memory: 38 };

/* ------------------------------------------------------------- helpers */

const hexToRgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)).join(", ");

function setVar(name, value) {
  document.documentElement.style.setProperty(name, value);
}

function icon(name) {
  return `<span class="ico">${ICONS[name] || ""}</span>`;
}

function brandSvg(key) {
  const d = (window.BRAND_ICONS || {})[key] || "";
  return `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="${d}"/></svg>`;
}

function appIcon(app, cls) {
  if (app.stroke) return `<span class="${cls}" style="background:${app.color}">${ICONS[app.icon]}</span>`;
  return `<span class="${cls}" style="background:${app.color}">${brandSvg(app.icon)}</span>`;
}

function moduleClass(name) {
  return "module-" + name.replace(/[^a-z0-9]+/gi, "-").toLowerCase();
}

/* -------------------------------------------------------------- the bar */

function buildBar() {
  const left = $("#barLeft");
  const center = $("#barCenter");
  const right = $("#barRight");
  left.innerHTML = "";
  center.innerHTML = "";
  right.innerHTML = "";
  for (const name of state.waybar.modulesLeft) left.append(buildModule(name));
  for (const name of state.waybar.modulesCenter) center.append(buildModule(name));
  for (const name of state.waybar.modulesRight) right.append(buildModule(name));
}

function buildModule(name) {
  const pill = document.createElement("div");
  pill.className = `pill ${moduleClass(name)}`;
  const quickPages = { network: "network", bluetooth: "bluetooth", battery: "battery", pulseaudio: "audio", "custom/power": "power" };
  if (quickPages[name]) {
    pill.dataset.quick = quickPages[name];
    pill.title = `Click for ${quickPages[name]} options`;
    pill.addEventListener("click", () => toggleQuick(quickPages[name]));
  }
  switch (name) {
    case "group/wlan": {
      pill.classList.add("group");
      pill.innerHTML = "";
      const sub = document.createElement("div");
      sub.className = "subpills";
      for (const subName of ["network", "bluetooth", "battery"]) {
        const sp = document.createElement("div");
        sp.className = `subpill ${moduleClass(subName)}`;
        if (subName === "network") sp.innerHTML = `${icon("wifi")}<span>home</span>`;
        else if (subName === "bluetooth") sp.innerHTML = `${icon("bluetooth")}<span>on</span>`;
        else if (subName === "battery") sp.innerHTML = `${icon("battery")}<span>86%</span>`;
        sp.dataset.quick = subName;
        sp.title = `Click for ${subName} options`;
        sp.addEventListener("click", () => toggleQuick(subName));
        sub.append(sp);
      }
      pill.append(sub);
      break;
    }
    case "hyprland/workspaces": {
      for (let i = 1; i <= 5; i++) {
        const ws = document.createElement("span");
        ws.className = "ws" + (i === 1 ? " active" : i === 2 ? " occupied" : "");
        ws.textContent = String(i);
        pill.append(ws);
      }
      pill.title = "Workspaces";
      break;
    }
    case "hyprland/window":
      pill.innerHTML = `${icon("terminal")}<span class="win-title">kitty — ~</span>`;
      break;
    case "clock":
      pill.innerHTML = '<span id="clockPill">--:--</span>';
      pill.title = "Clock · waybar/clock";
      break;
    case "cpu":
      pill.innerHTML = `${icon("cpu")}<span>12%</span>`;
      statRefs.cpu = pill.querySelector("span:last-child");
      break;
    case "memory":
      pill.innerHTML = `${icon("memory")}<span>38%</span>`;
      statRefs.memory = pill.querySelector("span:last-child");
      break;
    case "network":
      pill.innerHTML = `${icon("wifi")}<span>home</span>`;
      break;
    case "bluetooth":
      pill.innerHTML = `${icon("bluetooth")}<span>on</span>`;
      break;
    case "pulseaudio":
      pill.innerHTML = `${icon("audio")}<span>62%</span>`;
      break;
    case "battery":
      pill.innerHTML = `${icon("battery")}<span>86%</span>`;
      break;
    case "custom/win-min":
      pill.textContent = "●";
      pill.title = "Minimize the active window";
      break;
    case "custom/win-max":
      pill.textContent = "●";
      pill.title = "Maximize / restore the active window";
      break;
    case "custom/win-close":
      pill.textContent = "●";
      pill.title = "Close the active window";
      break;
    case "custom/power":
      pill.innerHTML = icon("power");
      pill.title = "Power menu (SUPER + SHIFT + E)";
      break;
    case "tray":
      pill.innerHTML = '<span class="win-title">tray</span>';
      break;
    case "temperature":
      pill.innerHTML = "<span>44°C</span>";
      break;
    case "custom/media":
      pill.innerHTML = '<span class="win-title">now playing</span>';
      break;
    default:
      pill.innerHTML = `<span class="win-title">${name}</span>`;
  }
  return pill;
}

/* ------------------------------------------------------------- the dock */

function buildDock() {
  const dock = $("#dock");
  dock.innerHTML = "";

  const launchBtn = document.createElement("button");
  launchBtn.type = "button";
  launchBtn.className = "dock-btn dock-launch";
  launchBtn.title = "Applications (nine-dot app drawer)";
  launchBtn.innerHTML = ICONS.grid;
  launchBtn.addEventListener("click", () => setScreen("launcher"));
  dock.append(launchBtn);

  const divider = document.createElement("span");
  divider.className = "dock-sep";
  dock.append(divider);

  const pinned = APPS.filter((a) => a.pinned);
  pinned.forEach((app, i) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "dock-btn" + (i === 0 ? " running active" : i === 1 ? " running" : "");
    btn.title = app.name + " · " + app.sub;
    btn.innerHTML = appIcon(app, "dock-icon");
    dock.append(btn);
  });
}

/* ---------------------------------------------------------------- clocks */

function updateClocks() {
  const now = new Date();
  const time = now.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  const pill = $("#clockPill");
  if (pill) pill.textContent = time;
  const lockClock = $("#lockClock");
  if (lockClock) lockClock.textContent = time;
  const lockDate = $("#lockDate");
  if (lockDate) lockDate.textContent = now.toLocaleDateString("en-GB", { weekday: "long", day: "2-digit", month: "long" });

  const sideClock = $("#sideClock");
  if (sideClock) sideClock.textContent = time;
  const sideDate = $("#sideDate");
  if (sideDate) sideDate.textContent = now.toLocaleDateString("en-GB", { weekday: "short", day: "2-digit", month: "short" });
  const sideUptime = $("#sideUptime");
  if (sideUptime) {
    const mins = Math.max(0, Math.floor((Date.now() - state.startedAt) / 60000));
    const h = Math.floor(mins / 60);
    sideUptime.textContent = `up ${h > 0 ? h + "h " : ""}${mins % 60}m`;
  }
}

/* -------------------------------------------------- launcher (sidebar + list) */

function buildRofi() {
  const list = $("#rofiList");
  list.innerHTML = "";
  APPS.forEach((app, i) => {
    const row = document.createElement("div");
    row.className = "app" + (i === 0 ? " on" : "");
    row.setAttribute("role", "option");
    row.setAttribute("aria-selected", i === 0 ? "true" : "false");

    const text = document.createElement("span");
    text.className = "app-text";
    const name = document.createElement("span");
    name.className = "app-name";
    name.textContent = app.name;
    const sub = document.createElement("span");
    sub.className = "app-sub";
    sub.textContent = app.sub;
    text.append(name, sub);

    row.innerHTML = appIcon(app, "app-tile");
    row.append(text);
    list.append(row);
  });
  $("#rofiCount").textContent = `${APPS.length} apps · real icons from your icon theme`;
}

function buildFileIcons() {
  for (const el of $$("#repoList .fi")) el.innerHTML = ICONS[el.dataset.i] || "";
}

function buildSwatches() {
  for (const sel of ["#ffSwatches", "#sideSwatches"]) {
    const box = $(sel);
    if (!box) continue;
    box.innerHTML = "";
    for (const key of SWATCH_KEYS) {
      const sw = document.createElement("i");
      sw.style.background = `var(--${key})`;
      sw.title = key;
      box.append(sw);
    }
  }
}

function buildChips() {
  const t = state.theme;
  const h = t.hypr;
  const items = [
    ["hyprland", "0.57+ · lua"],
    ["gaps", `${h.gaps_in} in / ${h.gaps_out} out`],
    ["corners", `${h.rounding}px`],
    ["border", `${h.border_size}px`],
    ["blur", `${h.blur.variant} · ${h.blur.passes} passes`],
    ["glass", `dock ${Math.round((t.dock?.opacity ?? 0.62) * 100)}% · kitty blur ${t.terminal.blur ?? 24}`],
    ["font", t.font],
  ];
  if (state.waybarError) items.unshift(["waybar error", state.waybarError, true]);
  const box = $("#chips");
  box.innerHTML = "";
  for (const [label, value, bad] of items) {
    const chip = document.createElement("span");
    chip.className = "chip" + (bad ? " bad" : "");
    const b = document.createElement("b");
    b.textContent = label;
    chip.append(b, document.createTextNode(value));
    box.append(chip);
  }
}

/* ------------------------------------------------------------ apply state */

function applyState(next) {
  state.theme = next.theme;
  state.waybar = next.waybar;
  state.stamp = next.stamp;

  const t = next.theme;
  const p = t.palette;
  for (const [key, value] of Object.entries(p)) {
    setVar(`--${key}`, value);
    setVar(`--${key}-rgb`, hexToRgb(value));
  }

  const h = t.hypr;
  setVar("--gaps-in", `${h.gaps_in}px`);
  setVar("--gaps-out", `${h.gaps_out}px`);
  setVar("--border", `${h.border_size}px`);
  setVar("--rounding", `${h.rounding}px`);

  const b = t.bar;
  setVar("--bar-h", `${next.waybar.height}px`);
  setVar("--bar-radius", `${b.radius}px`);
  setVar("--bar-margin", `${b.margin}px`);
  setVar("--bar-gap", `${b.gap}px`);
  setVar("--bar-border", `${b.border ?? 1}px`);
  setVar("--bar-opacity", String(b.opacity));

  const dock = t.dock || {};
  setVar("--dock-opacity", String(dock.opacity ?? 0.62));
  setVar("--dock-icon", `${dock.icon ?? 44}px`);
  setVar("--dock-radius", `${dock.radius ?? 18}px`);

  const term = t.terminal;
  setVar("--term-opacity", String(term.opacity));
  setVar("--term-pad", `${term.padding}px`);
  setVar("--term-blur", `${term.blur ?? 24}px`);

  setVar("--launcher-w", `${t.launcher.width}px`);
  setVar("--launcher-side", `${t.launcher.sidebar ?? 240}px`);
  setVar("--launcher-opacity", String(t.launcher.opacity));
  setVar("--launcher-radius", `${t.launcher.radius ?? 18}px`);
  setVar("--notify-w", `${t.notify.width}px`);
  setVar("--notify-opacity", String(t.notify.opacity));
  setVar("--notify-radius", `${t.notify.radius}px`);

  document.title = `${t.name} · ${t.shell || "pixaven"} · live preview`;
  $("#themeName").textContent = t.name;
  $("#themeTagline").textContent = `${t.shell || "pixaven"} shell · ${t.tagline} · Hyprland 0.57+ · Lua dotfiles`;
  $("#ffTheme").textContent = `${t.name} (${Object.keys(p).length} colors)`;
  $("#ffTerm").textContent = `kitty · ${term.font_size}pt · blur ${term.blur ?? 24}`;
  $("#toastBody").textContent = `theme/theme.json → ${Object.keys(p).length} colors, 8 fragments rebuilt`;

  $("#sideOs").textContent = t.os?.name || "Linux";
  $("#sideShell").textContent = `${t.shell || "pixaven"} shell`;
  $("#sideTheme").textContent = t.name;

  const wp = $("#wallpaper");
  if (wp.getAttribute("src") !== next.wallpaper) wp.src = next.wallpaper;
  const lockWp = $("#lockWallpaper");
  if (lockWp.getAttribute("src") !== next.wallpaper) lockWp.src = next.wallpaper;

  buildBar();
  buildDock();
  buildChips();
  buildSwatches();
  updateClocks();
  fit();
  renderQuick();
}

/* ---------------------------------------------- quick settings card demo */

const QUICK_CONTENT = {
  network: () => `
    <div class="qrow qcard"><span class="qdot">${icon("wifi")}</span><div class="qtext"><b>Wi-Fi</b><small>Connected to home</small></div><span class="qswitch on"></span></div>
    <div class="qsec">NEARBY NETWORKS</div>
    <div class="qrow active"><span class="qdot">${icon("wifi")}</span><div class="qtext"><b>home</b><small>92% · WPA2</small></div><button class="qbtn">Disconnect</button></div>
    <div class="qrow"><span class="qdot">${icon("wifi")}</span><div class="qtext"><b>home_5G</b><small>74% · WPA2</small></div><button class="qbtn">Connect</button></div>
    <div class="qrow"><span class="qdot">${icon("wifi")}</span><div class="qtext"><b>Cafe Guest</b><small>41% · open</small></div><button class="qbtn">Connect</button></div>
    <button class="qfoot">Network settings</button>`,
  bluetooth: () => `
    <div class="qrow qcard"><span class="qdot">${icon("bluetooth")}</span><div class="qtext"><b>Bluetooth</b><small>On</small></div><span class="qswitch on"></span></div>
    <div class="qsec">DEVICES</div>
    <div class="qrow active"><span class="qdot">${icon("bluetooth")}</span><div class="qtext"><b>Pixaven Buds</b><small>Connected · 82%</small></div><button class="qbtn">Disconnect</button></div>
    <div class="qrow"><span class="qdot">${icon("bluetooth")}</span><div class="qtext"><b>Phone</b><small>Paired</small></div><button class="qbtn">Connect</button></div>
    <button class="qfoot">Scan for devices</button>
    <button class="qfoot">Bluetooth settings</button>`,
  battery: () => `
    <div class="qrow qcard"><span class="qdot">${icon("battery")}</span><div class="qtext"><b class="qbig">86%</b><small>Discharging · 4h 12m left</small></div></div>
    <div class="qbar"><i style="width:86%"></i></div>
    <div class="qsec">DETAILS</div>
    <div class="qinfo"><span>Power draw</span><b>6.4 W</b></div>
    <div class="qinfo"><span>Battery health</span><b>96%</b></div>
    <div class="qsec">POWER MODE</div>
    <div class="qprofiles"><button class="qbtn">Power saver</button><button class="qbtn primary">Balanced</button><button class="qbtn">Performance</button></div>
    <button class="qfoot">Power settings</button>`,
  audio: () => `
    <div class="qrow qcard"><span class="qdot">${icon("audio")}</span><div class="qtext"><b>Output volume</b><small>PipeWire · 62%</small></div><button class="qbtn">Mute</button></div>
    <div class="qbar accent"><i style="width:62%"></i></div>
    <div class="qsec">OUTPUT DEVICES</div>
    <div class="qrow active"><span class="qdot">${icon("audio")}</span><div class="qtext"><b>Built-in Speakers</b><small>Default output</small></div></div>
    <div class="qrow"><span class="qdot">${icon("audio")}</span><div class="qtext"><b>Pixaven Buds</b><small>Bluetooth</small></div><button class="qbtn">Use</button></div>
    <button class="qfoot">Sound settings</button>`,
  power: () => {
    const tiles = [
      ["lock", "Lock", "power"], ["logout", "Log out", "power"], ["suspend", "Suspend", "power"],
      ["reboot", "Reboot", "power"], ["shutdown", "Shut down", "power"], ["settings", "Settings", "power"],
    ];
    return `<div class="qgrid">${tiles.map(([id, label, ic]) => `<button class="qtile"><span class="qdot">${icon(ic)}</span><span>${label}</span></button>`).join("")}</div>`;
  },
};

const QUICK_TITLES = { network: "Wi-Fi", bluetooth: "Bluetooth", battery: "Battery", audio: "Sound", power: "Power" };
const QUICK_ICONS = { network: "wifi", bluetooth: "bluetooth", battery: "battery", audio: "audio", power: "power" };

function toggleQuick(page) {
  state.quick = state.quick === page ? null : page;
  renderQuick();
}

function renderQuick() {
  const canvas = $("#canvas");
  let panel = $("#quickPanel");
  if (!state.quick) {
    if (panel) panel.hidden = true;
    return;
  }
  if (!panel) {
    panel = document.createElement("div");
    panel.id = "quickPanel";
    panel.className = "quick-panel";
    canvas.append(panel);
  }
  panel.hidden = false;
  const page = state.quick;
  panel.innerHTML = `<div class="qhead"><span class="qdot">${icon(QUICK_ICONS[page])}</span><b>${QUICK_TITLES[page]}</b><button class="qclose" aria-label="Close">✕</button></div><div class="qsep"></div><div class="qbody">${QUICK_CONTENT[page]()}</div>`;
  panel.querySelector(".qclose").addEventListener("click", () => {
    state.quick = null;
    renderQuick();
  });
}

/* ------------------------------------------------------- scale, live feed */

function fit() {
  const screen = $("#screen");
  if (!screen) return;
  setVar("--scale", (screen.clientWidth / 1280).toFixed(5));
}

function setLive(file, at) {
  const label = $("#liveFile");
  if (!file) {
    label.textContent = "no changes yet";
    return;
  }
  const time = new Date(at || Date.now()).toLocaleTimeString("en-GB");
  label.textContent = `${file} · ${time}`;
  const live = $("#live");
  live.classList.remove("ping");
  void live.offsetWidth;
  live.classList.add("ping");
}

function flash() {
  const screen = $("#screen");
  screen.classList.remove("flash");
  void screen.offsetWidth;
  screen.classList.add("flash");
  setTimeout(() => screen.classList.remove("flash"), 900);
}

let flashTimer = null;

async function refresh(reason) {
  try {
    const res = await fetch("/api/state", { cache: "no-store" });
    if (!res.ok) return;
    const next = await res.json();
    if (!next || !next.theme) return;
    if (next.stamp === state.stamp) return;
    applyState(next);
    setLive(next.lastChange?.file, next.lastChange?.at);
    if (flashTimer) clearTimeout(flashTimer);
    flashTimer = setTimeout(() => flash(), 30);
    if (reason) console.log("preview updated:", reason);
  } catch (err) {
    console.warn("preview refresh failed", err);
  }
}

function connectEvents() {
  if (!("EventSource" in window)) return;
  try {
    const es = new EventSource("/events");
    es.addEventListener("reload", (ev) => {
      let info = {};
      try {
        info = JSON.parse(ev.data);
      } catch {
        /* ignore */
      }
      refresh(info.file);
    });
  } catch {
    /* the poll below still works */
  }
}

/* ------------------------------------------------------------------ init */

function setScreen(name) {
  for (const btn of $$(".tabs button")) {
    btn.classList.toggle("on", btn.dataset.screen === name);
    btn.setAttribute("aria-selected", btn.dataset.screen === name ? "true" : "false");
  }
  $("#screen").dataset.screen = name;
}

function initTabs() {
  for (const btn of $$(".tabs button")) {
    btn.addEventListener("click", () => setScreen(btn.dataset.screen));
  }
}

function initStats() {
  setInterval(() => {
    stats.cpu = Math.min(34, Math.max(4, stats.cpu + Math.round((Math.random() - 0.5) * 6)));
    stats.memory = Math.min(52, Math.max(30, stats.memory + Math.round((Math.random() - 0.5) * 2)));
    if (statRefs.cpu) statRefs.cpu.textContent = `${stats.cpu}%`;
    if (statRefs.memory) statRefs.memory.textContent = `${stats.memory}%`;
  }, 2600);
}

async function init() {
  buildRofi();
  buildDock();
  buildFileIcons();
  buildSwatches();
  initTabs();
  initStats();
  fit();
  updateClocks();
  new ResizeObserver(fit).observe($("#screen"));
  window.addEventListener("resize", fit);
  setInterval(updateClocks, 1000);

  await refresh();
  connectEvents();
  setInterval(() => refresh(), 1800); // fallback when SSE is buffered
}

init();
