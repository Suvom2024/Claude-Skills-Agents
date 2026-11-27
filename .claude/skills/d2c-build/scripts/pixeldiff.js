#!/usr/bin/env node

/**
 * pixeldiff.js — Pixel-diff comparison wrapper for d2c-build
 *
 * Usage: node pixeldiff.js <img1.png> <img2.png> <diff.png> [threshold] [flags]
 *
 * Compares two PNG images and outputs a diff image + statistics.
 * Handles dimension mismatches by cropping to the smaller of both images.
 *
 * Scoring (default = FOREGROUND):
 *   UI screenshots are mostly empty canvas — white/grey real estate that both
 *   images share for free. Scoring over the whole canvas lets that shared
 *   background dominate, so a page can read ~96% "matched" while a third of its
 *   actual content is wrong. To make the score mean something, the default
 *   metric scores ONLY over foreground (content) pixels and excludes the
 *   white/grey real estate from the denominator.
 *
 *     foreground error % = (differing content pixels) / (content pixels) * 100
 *
 *   A pixel counts as content when it is non-background in EITHER image (the
 *   union) — so both missing content (in the candidate) and spurious extra
 *   content are penalised. Background = near-neutral AND light (white/grey),
 *   any explicit --bg colour, or fully transparent. Pass --full-canvas to fall
 *   back to the legacy whole-canvas metric.
 *
 * Requires: npm install -g pixelmatch pngjs
 *
 * Output format (matches what d2c-build SKILL.md expects to parse):
 *   matched in: 15.2ms
 *   content pixels: 284426 of 3007820 (94.5% background excluded)
 *   different pixels: 102345
 *   error: 36.00%
 *   full-canvas error: 1.96%
 *
 *   `error:` is the FOREGROUND error (match score = 100 - error). `full-canvas
 *   error:` is the legacy whole-canvas number, printed for reference only. In
 *   --full-canvas mode `error:` is the whole-canvas number and the extra lines
 *   are omitted.
 */

const fs = require("fs");
const path = require("path");
const { execSync } = require("child_process");

/**
 * Resolve a module, falling back to the global node_modules directory.
 * Node's require() doesn't search global node_modules by default,
 * so when pixeldiff.js runs from ~/.claude/skills/ or ~/.agents/skills/,
 * globally-installed packages won't be found without this.
 */
function requireGlobal(name) {
  try {
    return require(name);
  } catch {
    // Get the global node_modules path and try from there
    const globalRoot = execSync("npm root -g", { encoding: "utf-8" }).trim();
    return require(require("path").join(globalRoot, name));
  }
}

const { PNG } = requireGlobal("pngjs");
// pixelmatch ships as a bare function (v5, CommonJS) or as an ESM-transpiled
// module exposing the function under `.default` (v7). Normalise both so the
// script works whether it resolves a local v5 or the global v7.
const _pixelmatch = requireGlobal("pixelmatch");
const pixelmatch =
  typeof _pixelmatch === "function" ? _pixelmatch : _pixelmatch.default;

const rawArgs = process.argv.slice(2);

// Parse optional flags (any position). Everything else is a positional arg, so
// existing callers that pass 3-4 positionals keep working unchanged.
let maskPath = null;
let contentPath = null; // --content: restrict scoring to these (bbox-derived) rects
let fullCanvas = false;
let autoBg = false; // --bg auto: detect the dominant page background colour
const bgColors = []; // extra background colours to exclude, as [r,g,b]
let bgLight = 230; // min channel value for the neutral-and-light "white/grey" rule
let bgChroma = 14; // max (max-min) channel spread for the neutral rule
let bgTol = 16; // +/- tolerance around explicit --bg colours
const args = [];

function parseHexColor(hex) {
  const m = /^#?([0-9a-fA-F]{6})$/.exec(String(hex).trim());
  if (!m) throw new Error(`--bg expects a 6-digit hex colour or "auto", got "${hex}"`);
  const n = parseInt(m[1], 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

try {
  for (let i = 0; i < rawArgs.length; i++) {
    const a = rawArgs[i];
    if (a === "--mask") maskPath = rawArgs[++i];
    else if (a === "--content") contentPath = rawArgs[++i];
    else if (a === "--full-canvas") fullCanvas = true;
    else if (a === "--bg") {
      const v = rawArgs[++i];
      if (v === "auto") autoBg = true;
      else bgColors.push(parseHexColor(v));
    } else if (a === "--bg-light") bgLight = parseInt(rawArgs[++i], 10);
    else if (a === "--bg-chroma") bgChroma = parseInt(rawArgs[++i], 10);
    else if (a === "--bg-tol") bgTol = parseInt(rawArgs[++i], 10);
    else args.push(a);
  }
} catch (e) {
  console.error(`Error: ${e.message}`);
  process.exit(1);
}

if (args.length < 3) {
  console.error(
    "Usage: node pixeldiff.js <image1.png> <image2.png> <diff.png> [threshold] [flags]"
  );
  console.error("  threshold: 0-1, smaller = more sensitive (default: 0.1)");
  console.error("Flags:");
  console.error(
    "  --mask regions.json   JSON array of { x, y, width, height } rects to EXCLUDE from scoring"
  );
  console.error(
    "  --content regions.json  restrict scoring to these (bbox-derived) content rects instead of the colour heuristic;"
  );
  console.error(
    "                          accepts { regions: [{ label, rect }] } (from content-mask.js) or a bare rect array"
  );
  console.error(
    "  --full-canvas         legacy metric: score over the whole canvas (no background exclusion)"
  );
  console.error(
    "  --bg <#rrggbb|auto>   extra background colour to exclude (repeatable); 'auto' detects the dominant page colour; white/grey excluded by default"
  );
  console.error(
    "  --bg-light <0-255>    min channel value for the neutral+light rule (default 230)"
  );
  console.error(
    "  --bg-chroma <0-255>   max channel spread for the neutral rule (default 14)"
  );
  console.error(
    "  --bg-tol <0-255>      +/- tolerance around explicit --bg colours (default 16)"
  );
  process.exit(1);
}

const [img1Path, img2Path, diffPath, thresholdStr] = args;
const threshold = parseFloat(thresholdStr || "0.1");

function loadMaskRects(maskFilePath) {
  if (!maskFilePath) return [];
  const raw = fs.readFileSync(maskFilePath, "utf8");
  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch (e) {
    throw new Error(`mask file is not valid JSON: ${e.message}`);
  }
  // Accept either a bare array of rects or an object with a `rects`/`regions` key.
  let rects;
  if (Array.isArray(parsed)) {
    rects = parsed;
  } else if (Array.isArray(parsed.rects)) {
    rects = parsed.rects;
  } else if (Array.isArray(parsed.regions)) {
    rects = parsed.regions.map((r) => r.rect || r);
  } else {
    throw new Error(
      "mask file must be a JSON array of rects, or an object with a `rects` or `regions` property"
    );
  }
  for (const r of rects) {
    if (
      !Number.isInteger(r.x) ||
      !Number.isInteger(r.y) ||
      !Number.isInteger(r.width) ||
      !Number.isInteger(r.height) ||
      r.x < 0 ||
      r.y < 0 ||
      r.width < 1 ||
      r.height < 1
    ) {
      throw new Error(
        `invalid mask rect ${JSON.stringify(r)} — need integer x/y ≥ 0 and width/height ≥ 1`
      );
    }
  }
  return rects;
}

// Content rects (from content-mask.js) restrict scoring to ground-truth
// regions. Accepts the same shapes as the mask loader, plus an optional
// per-rect `label` that is echoed back in the per-region breakdown.
function loadContentRects(contentFilePath) {
  if (!contentFilePath) return [];
  const raw = fs.readFileSync(contentFilePath, "utf8");
  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch (e) {
    throw new Error(`content file is not valid JSON: ${e.message}`);
  }
  let items;
  if (Array.isArray(parsed)) items = parsed;
  else if (Array.isArray(parsed.regions)) items = parsed.regions;
  else if (Array.isArray(parsed.rects)) items = parsed.rects;
  else {
    throw new Error(
      "content file must be a JSON array of rects, or an object with a `regions` or `rects` property"
    );
  }
  const out = [];
  for (const item of items) {
    const r = item.rect || item;
    if (
      !Number.isInteger(r.x) ||
      !Number.isInteger(r.y) ||
      !Number.isInteger(r.width) ||
      !Number.isInteger(r.height) ||
      r.x < 0 ||
      r.y < 0 ||
      r.width < 1 ||
      r.height < 1
    ) {
      throw new Error(
        `invalid content rect ${JSON.stringify(r)} — need integer x/y ≥ 0 and width/height ≥ 1`
      );
    }
    out.push({ x: r.x, y: r.y, width: r.width, height: r.height, label: item.label || null });
  }
  return out;
}

function zeroRectInPng(img, rect, w, h) {
  const x0 = Math.max(0, rect.x);
  const y0 = Math.max(0, rect.y);
  const x1 = Math.min(w, rect.x + rect.width);
  const y1 = Math.min(h, rect.y + rect.height);
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const idx = (w * y + x) << 2;
      img.data[idx] = 0;
      img.data[idx + 1] = 0;
      img.data[idx + 2] = 0;
      img.data[idx + 3] = 255;
    }
  }
}

// A pixel is "background" (white/grey real estate) when it is near-neutral AND
// light, OR matches an explicit --bg colour, OR is effectively transparent.
function isBackground(data, idx) {
  if (data[idx + 3] < 16) return true; // transparent canvas
  const r = data[idx];
  const g = data[idx + 1];
  const b = data[idx + 2];
  const mx = Math.max(r, g, b);
  const mn = Math.min(r, g, b);
  if (mx - mn <= bgChroma && mn >= bgLight) return true; // white / light grey
  for (const c of bgColors) {
    if (
      Math.abs(r - c[0]) <= bgTol &&
      Math.abs(g - c[1]) <= bgTol &&
      Math.abs(b - c[2]) <= bgTol
    ) {
      return true;
    }
  }
  return false;
}

// --bg auto: find the single most common colour in the reference image by
// quantising to 16 levels/channel. Returns its representative [r,g,b] only when
// it covers >= 35% of the (non-ignored) canvas — a share that high means it is
// the page background, not a content colour. Returns null otherwise so a design
// dominated by content (no single flat background) is left untouched.
function detectDominantColor(img, w, h, ignoredMask) {
  const counts = new Map();
  let considered = 0;
  for (let p = 0; p < w * h; p++) {
    if (ignoredMask && ignoredMask[p]) continue;
    const idx = p << 2;
    if (img.data[idx + 3] < 16) continue; // skip transparent
    const key =
      ((img.data[idx] >> 4) << 8) | ((img.data[idx + 1] >> 4) << 4) | (img.data[idx + 2] >> 4);
    counts.set(key, (counts.get(key) || 0) + 1);
    considered++;
  }
  if (considered === 0) return null;
  let topKey = -1;
  let topCount = 0;
  for (const [k, c] of counts) {
    if (c > topCount) {
      topCount = c;
      topKey = k;
    }
  }
  if (topCount / considered < 0.35) return null;
  // Bucket centre (level*16 + 8) is within bgTol of every colour in the bucket.
  return [((topKey >> 8) & 15) * 16 + 8, ((topKey >> 4) & 15) * 16 + 8, (topKey & 15) * 16 + 8];
}

// Validate inputs
if (!fs.existsSync(img1Path)) {
  console.error(`Error: File not found: ${img1Path}`);
  process.exit(1);
}
if (!fs.existsSync(img2Path)) {
  console.error(`Error: File not found: ${img2Path}`);
  process.exit(1);
}

const startTime = performance.now();

// Read both images
const img1 = PNG.sync.read(fs.readFileSync(img1Path));
const img2 = PNG.sync.read(fs.readFileSync(img2Path));

// Handle dimension mismatch by cropping to the smaller dimensions
const width = Math.min(img1.width, img2.width);
const height = Math.min(img1.height, img2.height);

// Warn if dimensions differ significantly (>20%)
const widthDiff = Math.abs(img1.width - img2.width) / Math.max(img1.width, img2.width);
const heightDiff = Math.abs(img1.height - img2.height) / Math.max(img1.height, img2.height);
if (widthDiff > 0.2 || heightDiff > 0.2) {
  console.warn(
    `Warning: significant dimension mismatch — image1: ${img1.width}x${img1.height}, image2: ${img2.width}x${img2.height}. ` +
    `Cropping to ${width}x${height}. ${((1 - (width * height) / (Math.max(img1.width, img2.width) * Math.max(img1.height, img2.height))) * 100).toFixed(1)}% of the larger image is excluded from comparison.`
  );
}

function cropImage(img, w, h) {
  if (img.width === w && img.height === h) {
    return img;
  }
  const cropped = new PNG({ width: w, height: h });
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const srcIdx = (img.width * y + x) << 2;
      const dstIdx = (w * y + x) << 2;
      cropped.data[dstIdx] = img.data[srcIdx];
      cropped.data[dstIdx + 1] = img.data[srcIdx + 1];
      cropped.data[dstIdx + 2] = img.data[srcIdx + 2];
      cropped.data[dstIdx + 3] = img.data[srcIdx + 3];
    }
  }
  return cropped;
}

const cropped1 = cropImage(img1, width, height);
const cropped2 = cropImage(img2, width, height);
const diff = new PNG({ width, height });

let maskRects = [];
try {
  maskRects = loadMaskRects(maskPath);
} catch (e) {
  console.error(`Error loading mask: ${e.message}`);
  process.exit(1);
}

// Build the set of explicitly-ignored pixels from the mask rects. These are
// excluded from the foreground denominator entirely (NOT zeroed-to-matching,
// which would pad the score with free hits). They are still zeroed in the
// pixel buffers so they never show up as noise in the diff image.
const totalPixels = width * height;
const ignored = maskRects.length ? new Uint8Array(totalPixels) : null;
for (const r of maskRects) {
  const x0 = Math.max(0, r.x);
  const y0 = Math.max(0, r.y);
  const x1 = Math.min(width, r.x + r.width);
  const y1 = Math.min(height, r.y + r.height);
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) ignored[y * width + x] = 1;
  }
  zeroRectInPng(cropped1, r, width, height);
  zeroRectInPng(cropped2, r, width, height);
}

// Load content rects (--content). When present they REPLACE the colour
// heuristic: scoring is restricted to the union of these (bbox-derived) rects,
// which counts light-coloured surfaces the colour rule would skip and is
// immune to the page background colour.
let contentRects = [];
try {
  contentRects = loadContentRects(contentPath);
} catch (e) {
  console.error(`Error loading content rects: ${e.message}`);
  process.exit(1);
}
const useBboxContent = contentRects.length > 0;
const rectMask = useBboxContent ? new Uint8Array(totalPixels) : null;
for (const r of contentRects) {
  const x0 = Math.max(0, r.x);
  const y0 = Math.max(0, r.y);
  const x1 = Math.min(width, r.x + r.width);
  const y1 = Math.min(height, r.y + r.height);
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) rectMask[y * width + x] = 1;
  }
}

// --bg auto: detect the dominant page background colour from the reference and
// add it to the excluded set. Only relevant in colour mode (bbox content does
// not use the colour heuristic).
let autoBgColor = null;
if (autoBg && !useBboxContent) {
  autoBgColor = detectDominantColor(cropped1, width, height, ignored);
  if (autoBgColor) bgColors.push(autoBgColor);
}

// Run pixelmatch to produce the diff image and the whole-canvas diff count.
// includeAA:false means anti-aliased pixels are detected and NOT counted as
// differences (drawn yellow), while real differences are drawn red.
const fullCanvasDiffPixels = pixelmatch(
  cropped1.data,
  cropped2.data,
  diff.data,
  width,
  height,
  { threshold, includeAA: false }
);

// Write diff image
fs.writeFileSync(diffPath, PNG.sync.write(diff));

// A pixel in the diff image is a counted difference when it is red (R high,
// G low) — the same test the region analysis uses below — which excludes the
// yellow anti-aliasing pixels pixelmatch chose not to count.
function isDiffPixel(idx) {
  return diff.data[idx] > 200 && diff.data[idx + 1] < 50;
}

// Foreground pass: count differing pixels inside the content set. Content is
// either the bbox-derived rects (--content) or the colour-foreground union
// (default), minus any --mask ignore region.
let contentPixels = 0;
let foregroundDiffPixels = 0;
for (let p = 0; p < totalPixels; p++) {
  if (ignored && ignored[p]) continue;
  const idx = p << 2;
  const isContent = useBboxContent
    ? rectMask[p] === 1
    : !isBackground(cropped1.data, idx) || !isBackground(cropped2.data, idx);
  if (!isContent) continue;
  contentPixels++;
  if (isDiffPixel(idx)) foregroundDiffPixels++;
}

// Per-region breakdown (bbox mode): each rect's own foreground score, worst
// match first — the actionable heatmap that a single number hides.
let regionStats = null;
if (useBboxContent) {
  regionStats = contentRects.map((r) => {
    const x0 = Math.max(0, r.x);
    const y0 = Math.max(0, r.y);
    const x1 = Math.min(width, r.x + r.width);
    const y1 = Math.min(height, r.y + r.height);
    let rc = 0;
    let rd = 0;
    for (let y = y0; y < y1; y++) {
      for (let x = x0; x < x1; x++) {
        const p = y * width + x;
        if (ignored && ignored[p]) continue;
        rc++;
        if (isDiffPixel(p << 2)) rd++;
      }
    }
    const rErr = rc > 0 ? (rd / rc) * 100 : 0;
    return {
      label: r.label,
      x: r.x,
      y: r.y,
      width: r.width,
      height: r.height,
      contentPixels: rc,
      diffPixels: rd,
      error: parseFloat(rErr.toFixed(2)),
      match: parseFloat((100 - rErr).toFixed(1)),
    };
  });
  regionStats.sort((a, b) => a.match - b.match);
}

const elapsed = (performance.now() - startTime).toFixed(1);
const fullCanvasError = (fullCanvasDiffPixels / totalPixels) * 100;

// When the image is entirely background (no content in either image) there is
// nothing to score over — fall back to the whole-canvas number rather than
// dividing by zero, and say so.
const noForeground = contentPixels === 0;
if (noForeground && !fullCanvas) {
  console.warn(
    "Warning: no foreground content detected (image is effectively all background); reporting full-canvas error."
  );
}
const foregroundError = noForeground
  ? fullCanvasError
  : (foregroundDiffPixels / contentPixels) * 100;

// Headline error drives the match score parsed by the skill (100 - error).
const headlineError = fullCanvas ? fullCanvasError : foregroundError;
const headlineDiffPixels = fullCanvas
  ? fullCanvasDiffPixels
  : noForeground
    ? fullCanvasDiffPixels
    : foregroundDiffPixels;
// Fraction of the canvas NOT scored as content (excluded as background or
// outside the bbox regions) — mode-agnostic.
const bgExcludedPct = (((totalPixels - contentPixels) / totalPixels) * 100).toFixed(1);
const contentSource = useBboxContent
  ? "bbox"
  : noForeground
    ? "none"
    : autoBgColor
      ? "color+auto-bg"
      : "color";

// Output in the format d2c-build expects
console.log(`matched in: ${elapsed}ms`);
if (!fullCanvas) {
  console.log(
    `content pixels: ${contentPixels} of ${totalPixels} (${bgExcludedPct}% excluded, source: ${contentSource})`
  );
}
console.log(`different pixels: ${headlineDiffPixels}`);
console.log(`error: ${headlineError.toFixed(2)}%`);
if (!fullCanvas) {
  console.log(`full-canvas error: ${fullCanvasError.toFixed(2)}%`);
}
if (autoBgColor) {
  const hex = autoBgColor.map((c) => c.toString(16).padStart(2, "0")).join("");
  console.log(`auto background: #${hex}`);
}
// Per-region heatmap (worst match first), human-readable on its own line.
if (regionStats && regionStats.length) {
  const summary = regionStats
    .map((r) => `${r.label || `${r.x},${r.y}`} ${r.match}%`)
    .join(" | ");
  console.log(`content regions (worst→best): ${summary}`);
}

// Also output JSON for programmatic use
if (process.env.JSON_OUTPUT === "1") {
  console.log(
    JSON.stringify({
      mode: fullCanvas ? "full-canvas" : "foreground",
      contentSource,
      matchPercent: (100 - headlineError).toFixed(1),
      foregroundMatchPercent: (100 - foregroundError).toFixed(1),
      fullCanvasMatchPercent: (100 - fullCanvasError).toFixed(1),
      diffPixels: headlineDiffPixels,
      foregroundDiffPixels: noForeground ? null : foregroundDiffPixels,
      fullCanvasDiffPixels,
      contentPixels,
      totalPixels,
      backgroundExcludedPercent: parseFloat(bgExcludedPct),
      autoBackground: autoBgColor
        ? `#${autoBgColor.map((c) => c.toString(16).padStart(2, "0")).join("")}`
        : null,
      error: parseFloat(headlineError.toFixed(2)),
      foregroundError: parseFloat(foregroundError.toFixed(2)),
      fullCanvasError: parseFloat(fullCanvasError.toFixed(2)),
      regions: regionStats,
      width,
      height,
      threshold,
      elapsed: parseFloat(elapsed),
    })
  );
}

// Region output: connected-component analysis on diff pixels
if (process.env.REGIONS_OUTPUT === "1") {
  const MIN_CLUSTER_PIXELS = 100; // Ignore noise clusters smaller than this
  const MERGE_DISTANCE = 10; // Merge clusters within this many pixels of each other

  // Build a boolean grid of "is this pixel different?"
  const isDiff = new Uint8Array(width * height);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const idx = (width * y + x) << 2;
      // Diff image marks differences with red pixels (R=255, G=0, B=0).
      // Matching pixels are drawn as faded gray (R≈237, G≈237, B≈237).
      // Check R high AND G low to distinguish diff pixels from matching.
      isDiff[y * width + x] = (diff.data[idx] > 200 && diff.data[idx + 1] < 50) ? 1 : 0;
    }
  }

  // Flood-fill connected components (4-connectivity)
  const labels = new Int32Array(width * height).fill(-1);
  const bboxes = []; // { x0, y0, x1, y1, count }
  let nextLabel = 0;

  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const pos = y * width + x;
      if (!isDiff[pos] || labels[pos] !== -1) continue;

      // BFS flood fill
      const label = nextLabel++;
      const bbox = { x0: x, y0: y, x1: x, y1: y, count: 0 };
      const queue = [pos];
      labels[pos] = label;

      while (queue.length > 0) {
        const cur = queue.pop();
        const cx = cur % width;
        const cy = (cur - cx) / width;

        bbox.x0 = Math.min(bbox.x0, cx);
        bbox.y0 = Math.min(bbox.y0, cy);
        bbox.x1 = Math.max(bbox.x1, cx);
        bbox.y1 = Math.max(bbox.y1, cy);
        bbox.count++;

        // 4-connectivity neighbors
        const neighbors = [
          cy > 0 ? cur - width : -1,
          cy < height - 1 ? cur + width : -1,
          cx > 0 ? cur - 1 : -1,
          cx < width - 1 ? cur + 1 : -1,
        ];
        for (const n of neighbors) {
          if (n >= 0 && isDiff[n] && labels[n] === -1) {
            labels[n] = label;
            queue.push(n);
          }
        }
      }

      bboxes.push(bbox);
    }
  }

  // Filter out noise clusters
  let regions = bboxes.filter((b) => b.count >= MIN_CLUSTER_PIXELS);

  // Merge clusters within MERGE_DISTANCE of each other
  let merged = true;
  while (merged) {
    merged = false;
    for (let i = 0; i < regions.length; i++) {
      for (let j = i + 1; j < regions.length; j++) {
        const a = regions[i];
        const b = regions[j];
        if (
          a.x0 - MERGE_DISTANCE <= b.x1 &&
          a.x1 + MERGE_DISTANCE >= b.x0 &&
          a.y0 - MERGE_DISTANCE <= b.y1 &&
          a.y1 + MERGE_DISTANCE >= b.y0
        ) {
          // Merge b into a
          a.x0 = Math.min(a.x0, b.x0);
          a.y0 = Math.min(a.y0, b.y0);
          a.x1 = Math.max(a.x1, b.x1);
          a.y1 = Math.max(a.y1, b.y1);
          a.count += b.count;
          regions.splice(j, 1);
          merged = true;
          break;
        }
      }
      if (merged) break;
    }
  }

  // Sort by diff pixel count descending (highest impact first)
  regions.sort((a, b) => b.count - a.count);

  const regionOutput = regions.map((r) => ({
    x: r.x0,
    y: r.y0,
    w: r.x1 - r.x0 + 1,
    h: r.y1 - r.y0 + 1,
    diffPixels: r.count,
    errorPercent: parseFloat(((r.count / totalPixels) * 100).toFixed(2)),
  }));

  console.log(JSON.stringify({ regions: regionOutput }));
}
