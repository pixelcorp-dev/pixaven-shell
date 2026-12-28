// pixaven logo and banner generator.
//
// Draws the Pixelated Heaven mark as crisp pixel art (1 unit = 1 pixel):
//   - a terminal window with a "> _" prompt
//   - a crescent moon and stars above it
//   - soft hills around the window
// and a wide banner with the "PIXAVEN — PIXELATED HEAVEN" wordmark.
//
// Colors come from a small map, so theme/apply.mjs can recolor everything
// from theme/theme.json:
//   a = accent (window + prompt)   y = moon and stars
//   l = light hills                d = dark hills
//   t = wordmark                   s = subtitle         o = dashes
//
// It also builds the fastfetch ASCII art (half-block characters) from the
// same pixel grid, so the terminal picture is the same logo.

export const GRID_W = 46;
export const GRID_H = 29;

// 5x7 wordmark font: P I X A V E N
const FONT5 = {
  P: ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
  I: ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
  X: ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
  A: ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
  V: ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
  E: ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
  N: ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
};

// 3x5 subtitle font: P I X E L A T D H V N
const FONT3 = {
  P: ["110", "101", "110", "100", "100"],
  I: ["111", "010", "010", "010", "111"],
  X: ["101", "101", "010", "101", "101"],
  E: ["111", "100", "110", "100", "111"],
  L: ["100", "100", "100", "100", "111"],
  A: ["010", "101", "111", "101", "101"],
  T: ["111", "010", "010", "010", "010"],
  D: ["110", "101", "101", "101", "110"],
  H: ["101", "101", "111", "101", "101"],
  V: ["101", "101", "101", "101", "010"],
  N: ["101", "111", "111", "101", "101"],
  " ": ["00", "00", "00", "00", "00"],
};

export function buildGrid() {
  const g = Array.from({ length: GRID_H }, () => Array(GRID_W).fill("."));
  const set = (x, y, c) => {
    if (x >= 0 && x < GRID_W && y >= 0 && y < GRID_H) g[y][x] = c;
  };

  // --- terminal window (outline only) ---
  for (let x = 16; x <= 30; x++) {
    set(x, 11, "a");
    set(x, 22, "a");
  }
  for (let y = 11; y <= 22; y++) {
    set(16, y, "a");
    set(30, y, "a");
  }
  // title dots
  set(19, 14, "a");
  set(21, 14, "a");
  set(23, 14, "a");
  // prompt ">" and cursor "_"
  set(19, 17, "a");
  set(20, 18, "a");
  set(19, 19, "a");
  set(23, 20, "a");
  set(24, 20, "a");
  set(25, 20, "a");

  // --- crescent moon (right of the window) ---
  const outer = { x: 36.6, y: 9.4, r: 5.4 };
  const inner = { x: 34.2, y: 8.9, r: 4.5 };
  for (let y = 2; y <= 17; y++) {
    for (let x = 29; x <= 43; x++) {
      const dOut = Math.hypot(x - outer.x, y - outer.y);
      const dIn = Math.hypot(x - inner.x, y - inner.y);
      if (dOut <= outer.r && dIn > inner.r) set(x, y, "y");
    }
  }

  // --- stars ---
  const star = (cx, cy, arm, c = "y") => {
    for (let d = -arm; d <= arm; d++) {
      set(cx + d, cy, c);
      set(cx, cy + d, c);
    }
  };
  star(9, 10, 2);
  star(24, 4, 1);
  star(41, 16, 1);
  set(15, 4, "y");
  set(28, 6, "y");
  set(42, 21, "y");
  set(6, 18, "y");
  set(13, 14, "y");
  set(43, 12, "y");

  // --- hills (drawn last: they sit in front of the window bottom) ---
  const mound = (cx, baseY, halfWidth, height, light = "l", dark = "d") => {
    for (let dx = -halfWidth; dx <= halfWidth; dx++) {
      const t = 1 - Math.abs(dx) / halfWidth;
      const top = baseY - Math.round(height * Math.pow(Math.max(t, 0), 0.75));
      for (let y = top; y <= baseY; y++) set(cx + dx, y, y >= baseY - 1 ? dark : light);
    }
  };
  mound(15, 27, 5, 4);
  mound(29, 27, 5, 4);
  mound(42, 27, 4, 3);
  mound(8, 27, 8, 6);
  mound(22, 27, 9, 6);
  mound(36, 27, 8, 6);
  return g;
}

// ---------------------------------------------------------------- SVG output

function rects(cells, fillExpr) {
  // cells: [[x, y], ...] in grid units -> one <path> per color group
  let d = "";
  for (const [x, y] of cells) d += `M${x} ${y}h1v1h-1z`;
  return `<path fill="${fillExpr}" d="${d}"/>`;
}

function gridToSvg(g, offsetX, offsetY, colors, palette) {
  const groups = {};
  for (let y = 0; y < g.length; y++) {
    for (let x = 0; x < g[y].length; x++) {
      const c = g[y][x];
      if (c === ".") continue;
      (groups[c] ||= []).push([x + offsetX, y + offsetY]);
    }
  }
  const parts = [];
  for (const [c, cells] of Object.entries(groups)) {
    const key = colors[c];
    if (!key) continue;
    parts.push(rects(cells, palette[key] || key));
  }
  return parts.join("");
}

function textToCells(text, font, x0, y0, spacing) {
  const cells = [];
  let x = x0;
  for (const ch of text) {
    const glyph = font[ch];
    if (!glyph) {
      x += 2 + spacing;
      continue;
    }
    for (let row = 0; row < glyph.length; row++) {
      for (let col = 0; col < glyph[row].length; col++) {
        if (glyph[row][col] === "1") cells.push([x + col, y0 + row]);
      }
    }
    x += glyph[0].length + spacing;
  }
  return cells;
}

function measure(text, font, spacing) {
  let w = 0;
  for (const ch of text) w += ((font[ch] || ["00"])[0].length) + spacing;
  return w - spacing;
}

export const DEFAULT_COLORS = {
  a: "accent",
  y: "yellow",
  l: "subtext",
  d: "surface2",
  t: "text",
  s: "subtext",
  o: "overlay",
};

/** Symbol only. `palette` maps color names to hex values (from theme.json). */
export function logoSvg(palette, colors = DEFAULT_COLORS) {
  const g = buildGrid();
  const body = gridToSvg(g, 0, 0, colors, palette);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${GRID_W} ${GRID_H}" shape-rendering="crispEdges" role="img" aria-label="Pixelated Heaven logo">${body}</svg>\n`;
}

/** Logo + "PIXAVEN — PIXELATED HEAVEN" wordmark. */
export function bannerSvg(palette, colors = DEFAULT_COLORS) {
  const W = 104;
  const H = 60;
  const g = buildGrid();
  const symX = Math.round((W - GRID_W) / 2);
  let body = gridToSvg(g, symX, 2, colors, palette);

  // wordmark
  const word = "PIXAVEN";
  const wordW = measure(word, FONT5, 3);
  const wordX = Math.round((W - wordW) / 2);
  const wordY = 39;
  body += rects(textToCells(word, FONT5, wordX, wordY, 3), palette[colors.t]);
  // dashes on both sides of the wordmark
  const dashY = wordY + 3;
  const leftDash = [];
  for (let x = 10; x <= wordX - 4; x++) leftDash.push([x, dashY]);
  const rightDash = [];
  for (let x = wordX + wordW + 4; x <= W - 11; x++) rightDash.push([x, dashY]);
  body += rects([...leftDash, ...rightDash], palette[colors.o]);

  // subtitle
  const sub = "PIXELATED HEAVEN";
  const subW = measure(sub, FONT3, 1);
  const subX = Math.round((W - subW) / 2);
  body += rects(textToCells(sub, FONT3, subX, 50, 1), palette[colors.s]);

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" shape-rendering="crispEdges" role="img" aria-label="PIXAVEN — Pixelated Heaven">${body}</svg>\n`;
}

// ------------------------------------------------------------ fastfetch art

/** Half-block ASCII art.
 * One terminal character is about half as wide as it is tall, and a half
 * block (▀ ▄ █) draws 1 column x 2 rows. So one grid column per character and
 * two grid rows per text row keeps the real aspect ratio of the logo. */
export function fastfetchLines() {
  const g = buildGrid();
  const out = [];
  for (let y = 0; y < GRID_H; y += 2) {
    let line = "";
    for (let x = 0; x < GRID_W; x++) {
      const t = g[y][x] !== ".";
      const b = y + 1 < GRID_H && g[y + 1][x] !== ".";
      line += t && b ? "█" : t ? "▀" : b ? "▄" : " ";
    }
    out.push(line.replace(/\s+$/, ""));
  }
  // drop empty top and bottom lines
  while (out.length && out[0] === "") out.shift();
  while (out.length && out[out.length - 1] === "") out.pop();
  return out;
}

// Pure white version for places that recolor it with CSS (preview brand mark)
export function monoLogoSvg(color = "#ffffff") {
  const g = buildGrid();
  const cells = [];
  for (let y = 0; y < g.length; y++) for (let x = 0; x < g[y].length; x++) if (g[y][x] !== ".") cells.push([x, y]);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${GRID_W} ${GRID_H}" shape-rendering="crispEdges" role="img" aria-label="Pixelated Heaven logo">${rects(cells, color)}</svg>\n`;
}
