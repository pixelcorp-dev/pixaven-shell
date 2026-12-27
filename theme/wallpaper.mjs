#!/usr/bin/env node
// pixaven wallpaper generator (Pixelated Heaven).
// Draws a calm dawn landscape with soft gradients: night-blue sky, a hazy sun
// glow, layered hills and a quiet lake. Colors come from theme/theme.json.
// Pure Node (zlib only), no dependencies.
//
//   node theme/wallpaper.mjs
//
// Output: hypr/wallpapers/pixaven.png (1920x1080) and sddm/theme/background.png

import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { deflateSync } from "node:zlib";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const theme = JSON.parse(readFileSync(join(root, "theme/theme.json"), "utf8"));
const P = theme.palette;

const W = 1920;
const H = 1080;

const hex = (key) => {
  const h = P[key].slice(1);
  return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
};
const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const smooth = (e0, e1, x) => {
  const t = clamp((x - e0) / (e1 - e0));
  return t * t * (3 - 2 * t);
};
// small deterministic pseudo-random generator for the star field
let seed = 20261227;
const rnd = () => {
  seed = (seed * 1664525 + 1013904223) >>> 0;
  return seed / 4294967296;
};

// Sky stops: top -> horizon
const skyTop = mix(hex("crust"), hex("surface2"), 0.55);
const skyMid = mix(hex("base"), hex("accent"), 0.32);
const skyLow = mix(hex("accent2"), hex("peach"), 0.4);
const horizon = mix(hex("peach"), hex("yellow"), 0.45);
const hillFar = mix(hex("surface2"), hex("accent"), 0.22);
const hillNear = mix(hex("mantle"), hex("surface1"), 0.55);
const sunCol = mix(hex("yellow"), [255, 255, 255], 0.45);

const horizonY = H * 0.62;
const sunX = W * 0.7;
const sunY = horizonY - 90;

// stars in the upper sky
const stars = [];
for (let i = 0; i < 140; i++) {
  stars.push({ x: Math.floor(rnd() * W), y: Math.floor(rnd() * horizonY * 0.62), b: 0.25 + rnd() * 0.6, r: rnd() });
}

// hills: sum of sines, different per layer
function hill(x, layer) {
  if (layer === 0) return horizonY - 70 - 46 * Math.sin(x * 0.0021 + 0.6) - 26 * Math.sin(x * 0.0053 + 2.1) - 12 * Math.sin(x * 0.011 + 0.3);
  return horizonY - 14 - 34 * Math.sin(x * 0.0016 + 3.4) - 18 * Math.sin(x * 0.0042 + 1.0) - 8 * Math.sin(x * 0.009 + 4.2);
}

const px = Buffer.alloc(W * H * 3);
for (let y = 0; y < H; y++) {
  for (let x = 0; x < W; x++) {
    let c;
    if (y < horizonY) {
      // sky
      const t = y / horizonY;
      if (t < 0.45) c = mix(skyTop, skyMid, smooth(0, 0.45, t));
      else if (t < 0.8) c = mix(skyMid, skyLow, smooth(0.45, 0.8, t));
      else c = mix(skyLow, horizon, smooth(0.8, 1, t));

      // sun glow (wide halo + core)
      const dx = x - sunX;
      const dy = y - sunY;
      const d = Math.sqrt(dx * dx + dy * dy);
      const glow = Math.exp(-(d * d) / (2 * 340 * 340)) * 0.55;
      c = mix(c, horizon, glow);
      const core = 1 - smooth(58, 78, d);
      c = mix(c, sunCol, core * 0.95);
      // soft cloud bands
      const band = Math.sin(x * 0.004 + y * 0.012) * 0.5 + 0.5;
      const cloud = Math.exp(-Math.pow((y - horizonY * 0.72) / 70, 2)) * band * 0.16;
      c = mix(c, hex("text"), cloud);
      // stars fade toward the horizon and near the sun
      for (const s of stars) {
        if (Math.abs(s.y - y) - 1 > 0 || Math.abs(s.x - x) - 1 > 0) continue;
        if (s.x === x && s.y === y) {
          const a = s.b * (1 - t) * (1 - clamp(1 - d / 500));
          c = mix(c, hex("text"), clamp(a));
        }
      }
    } else {
      // hills and water
      const yFar = hill(x, 0);
      const yNear = hill(x, 1);
      if (y < yNear) {
        // far hills with haze: light near the top ridge
        const haze = smooth(yFar, yFar + 60, y);
        c = mix(mix(hillFar, skyLow, 0.35), hillFar, haze);
      } else {
        // near hills -> lake
        const lakeY = H * 0.9;
        if (y < lakeY) {
          const edge = smooth(yNear, yNear + 30, y);
          c = mix(mix(hillNear, skyLow, 0.22), hillNear, edge);
        } else {
          // water: mirror the warm horizon, a soft sun reflection column and gentle ripples
          const depth = smooth(lakeY, H, y);
          let w = mix(mix(skyLow, horizon, 0.55), hex("surface2"), 0.35 + depth * 0.3);
          const ripple = Math.sin(y * 0.26 + Math.sin(x * 0.011) * 2.4) * 0.5 + 0.5;
          const col = Math.exp(-Math.pow((x - sunX) / (130 + (y - lakeY) * 1.6), 2));
          w = mix(w, sunCol, col * (0.3 + ripple * 0.4));
          w = mix(w, hex("mantle"), depth * 0.45);
          c = w;
        }
      }
    }
    const i = (y * W + x) * 3;
    px[i] = Math.round(clamp(c[0], 0, 255));
    px[i + 1] = Math.round(clamp(c[1], 0, 255));
    px[i + 2] = Math.round(clamp(c[2], 0, 255));
  }
}

// ---------------------------------------------------------------- PNG encoder
function crc32(buf) {
  let c;
  const table = crc32.table || (crc32.table = (() => {
    const t = new Int32Array(256);
    for (let n = 0; n < 256; n++) {
      c = n;
      for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
      t[n] = c;
    }
    return t;
  })());
  let crc = 0xffffffff;
  for (let i = 0; i < buf.length; i++) crc = table[(crc ^ buf[i]) & 0xff] ^ (crc >>> 8);
  return (crc ^ 0xffffffff) >>> 0;
}

function chunk(type, data) {
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length);
  const body = Buffer.concat([Buffer.from(type, "ascii"), data]);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(body));
  return Buffer.concat([len, body, crc]);
}

function encodePng(w, h, rgbBuf) {
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0);
  ihdr.writeUInt32BE(h, 4);
  ihdr[8] = 8; // bit depth
  ihdr[9] = 2; // color type: truecolor
  const stride = w * 3;
  const raw = Buffer.alloc((stride + 1) * h);
  for (let y = 0; y < h; y++) {
    raw[y * (stride + 1)] = 1; // filter: Sub (good for smooth gradients)
    const row = y * stride;
    for (let x = 0; x < stride; x++) {
      const left = x >= 3 ? rgbBuf[row + x - 3] : 0;
      raw[y * (stride + 1) + 1 + x] = (rgbBuf[row + x] - left) & 0xff;
    }
  }
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk("IHDR", ihdr),
    chunk("IDAT", deflateSync(raw, { level: 9 })),
    chunk("IEND", Buffer.alloc(0)),
  ]);
}

const png = encodePng(W, H, px);
const dests = ["hypr/wallpapers/pixaven.png", "sddm/theme/background.png"];
for (const rel of dests) {
  writeFileSync(join(root, rel), png);
  console.log(`wrote ${rel} (${W}x${H}, ${(png.length / 1024).toFixed(0)} KB)`);
}
