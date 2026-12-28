#!/usr/bin/env node
// Pixelated Heaven (pixaven shell) live rice preview.
//
// Serves a browser render of the dotfiles on PORT (default 3000). It reads
// theme/theme.json and waybar/config.jsonc, watches the config folders, and
// pushes a Server-Sent Event to the page whenever a file changes. No
// dependencies: run `node preview/server.mjs`.

import { createServer } from "node:http";
import { readFile, stat } from "node:fs/promises";
import { watch } from "node:fs";
import { dirname, extname, join, normalize, sep } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "..");
const PUBLIC = join(HERE, "public");
const PORT = Number(process.env.PORT || 3000);
const HOST = process.env.HOST || "0.0.0.0";

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".woff2": "font/woff2",
  ".ico": "image/x-icon",
};

// Folders watched for live reload (recursive).
const WATCH = ["theme", "hypr", "waybar", "kitty", "rofi", "swaync"];
// Files whose changes are only noise (editor backups, the image being written).
const IGNORE = /(~$|\.swp$|\.tmp$|\.kate-swp$)/;

// ------------------------------------------------------------ change feed
const clients = new Set();
let lastChange = { file: "", at: new Date().toISOString() };
const history = [];
let timer = null;

function broadcast(rel) {
  const payload = `event: reload\ndata: ${JSON.stringify(lastChange)}\n\n`;
  for (const res of clients) {
    try {
      res.write(payload);
    } catch {
      clients.delete(res);
    }
  }
  console.log(`[change] ${rel}`);
}

function noteChange(rel) {
  const clean = rel.split(sep).join("/");
  if (IGNORE.test(clean)) return;
  if (clean === lastChange.file && Date.now() - Date.parse(lastChange.at) < 250) return;
  if (timer) clearTimeout(timer);
  timer = setTimeout(() => {
    timer = null;
    lastChange = { file: clean, at: new Date().toISOString() };
    history.push(lastChange);
    if (history.length > 40) history.shift();
    broadcast(clean);
  }, 140);
}

for (const rel of WATCH) {
  const path = join(ROOT, rel);
  try {
    watch(path, { recursive: true }, (_event, filename) => {
      noteChange(filename ? join(rel, filename.toString()) : rel);
    });
  } catch (err) {
    console.warn(`watch skipped: ${rel} (${err.message})`);
  }
}

// ------------------------------------------------------------------ state
function parseJsonc(text) {
  const clean = text
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/(^|[^:"'\\])\/\/.*$/gm, "$1")
    .replace(/,\s*([}\]])/g, "$1");
  return JSON.parse(clean);
}

async function buildState() {
  const [themeRaw, waybarRaw, wpStat] = await Promise.all([
    readFile(join(ROOT, "theme/theme.json"), "utf8"),
    readFile(join(ROOT, "waybar/config.jsonc"), "utf8").catch(() => "{}"),
    stat(join(ROOT, "hypr/wallpapers/pixaven.jpg")).catch(() => null),
  ]);
  const theme = JSON.parse(themeRaw);
  let waybar = {};
  let waybarError = null;
  try {
    waybar = parseJsonc(waybarRaw);
  } catch (err) {
    waybarError = String(err.message || err);
  }
  const wpVersion = Math.round(wpStat?.mtimeMs || 0);
  return {
    stamp: `${lastChange.at}|${wpVersion}|${waybarError || ""}|${JSON.stringify(theme).length}`,
    theme,
    waybar: {
      height: waybar.height ?? theme.bar.height,
      modulesLeft: waybar["modules-left"] ?? ["custom/launcher", "hyprland/workspaces", "hyprland/window"],
      modulesCenter: waybar["modules-center"] ?? ["clock"],
      modulesRight: waybar["modules-right"] ?? ["cpu", "memory", "network", "pulseaudio", "battery", "custom/power"],
      clockFormatAlt: waybar.clock?.["format-alt"] ?? "{:%a %d %b  %H:%M}",
    },
    waybarError,
    wallpaper: `/wallpapers/pixaven.jpg?v=${wpVersion}`,
    lastChange,
    history: history.slice(-10).reverse(),
  };
}

// ----------------------------------------------------------------- routes
function safeJoin(base, relPath) {
  const target = normalize(join(base, relPath));
  if (target !== base && !target.startsWith(base + sep)) return null;
  return target;
}

async function sendFile(res, file) {
  try {
    const data = await readFile(file);
    res.writeHead(200, {
      "Content-Type": MIME[extname(file).toLowerCase()] || "application/octet-stream",
      "Cache-Control": "no-store",
    });
    res.end(data);
  } catch {
    res.writeHead(404, { "Content-Type": "text/plain; charset=utf-8" });
    res.end("not found");
  }
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url || "/", "http://localhost");
  const path = decodeURIComponent(url.pathname);

  if (path === "/api/state") {
    try {
      const state = await buildState();
      res.writeHead(200, { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" });
      res.end(JSON.stringify(state));
    } catch (err) {
      res.writeHead(500, { "Content-Type": "application/json; charset=utf-8" });
      res.end(JSON.stringify({ error: String(err.message || err) }));
    }
    return;
  }

  if (path === "/events") {
    res.writeHead(200, {
      "Content-Type": "text/event-stream; charset=utf-8",
      "Cache-Control": "no-store, no-transform",
      Connection: "keep-alive",
      "X-Accel-Buffering": "no",
    });
    res.write(`event: hello\ndata: ${JSON.stringify(lastChange)}\n\n`);
    clients.add(res);
    const ping = setInterval(() => {
      try {
        res.write(": ping\n\n");
      } catch {
        /* closed */
      }
    }, 15000);
    req.on("close", () => {
      clearInterval(ping);
      clients.delete(res);
    });
    return;
  }

  if (path.startsWith("/wallpapers/")) {
    const file = safeJoin(join(ROOT, "hypr/wallpapers"), path.slice("/wallpapers/".length));
    if (!file) {
      res.writeHead(403).end("forbidden");
      return;
    }
    await sendFile(res, file);
    return;
  }

  const rel = path === "/" ? "index.html" : path.slice(1);
  const file = safeJoin(PUBLIC, rel);
  if (!file) {
    res.writeHead(403).end("forbidden");
    return;
  }
  await sendFile(res, file);
});

server.listen(PORT, HOST, () => {
  console.log(`Pixelated Heaven live preview on http://${HOST}:${PORT}`);
});
