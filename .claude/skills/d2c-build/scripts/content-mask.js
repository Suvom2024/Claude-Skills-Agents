#!/usr/bin/env node

/**
 * content-mask.js — turn Figma node bounding boxes into a content mask for pixeldiff.js
 *
 * Usage:
 *   node content-mask.js --node-file-map <map.json> --figma <figma-screenshot.png> --out <content-mask.json> [flags]
 *
 * Reads the `node_file_map` (each node's page-absolute `figma_bbox`) and the
 * Figma reference screenshot, then rasterises every node bbox into the
 * screenshot's PIXEL space and writes a content-mask file that pixeldiff.js
 * consumes via `--content`. The result restricts foreground scoring to the
 * ground-truth content regions — which (unlike the white/grey colour heuristic)
 * correctly counts light-coloured surfaces (e.g. a white card on a white page)
 * and is unaffected by the page background colour.
 *
 * Coordinate transform — does NOT assume a 1:1 mapping between Figma canvas
 * units and screenshot pixels (retina/2x exports and viewport captures break
 * that). Instead it derives the scale from the page EXTENT (the union of all
 * node bboxes, or an explicit --page-bbox) versus the screenshot's pixel size:
 *
 *     sx = imageWidth  / extentWidth
 *     sy = imageHeight / extentHeight
 *     rect_px = { x: (bbox.x - extentX) * sx, y: (bbox.y - extentY) * sy,
 *                 width: bbox.w * sx, height: bbox.h * sy }
 *
 * If the screenshot aspect ratio and the page-extent aspect ratio disagree
 * (sx vs sy differ by more than --aspect-tol, default 8%), the screenshot does
 * not tightly frame the page (letterboxing, wrong capture) so the transform is
 * unreliable: the script exits non-zero and the caller should fall back to the
 * colour-threshold foreground metric (run pixeldiff.js WITHOUT --content).
 *
 * Output (the `{ regions: [{ label, rect }] }` shape pixeldiff.js already parses):
 *   {
 *     "regions": [ { "label": "Header", "rect": { "x": 0, "y": 0, "width": 1280, "height": 80 } }, ... ],
 *     "coverage": 0.73,          // fraction of the canvas the regions cover
 *     "scale": { "sx": 1, "sy": 1 },
 *     "image": { "width": 1280, "height": 800 }
 *   }
 *
 * `coverage` lets the caller decide whether the map is fine-grained enough to be
 * worth using: when it is high (the bboxes tile most of the page, e.g. a few
 * section-level nodes), a bbox denominator ≈ the whole canvas and re-introduces
 * background dilution — prefer the colour-threshold default in that case.
 */

const fs = require("fs");
const { execSync } = require("child_process");

function requireGlobal(name) {
  try {
    return require(name);
  } catch {
    const globalRoot = execSync("npm root -g", { encoding: "utf-8" }).trim();
    return require(require("path").join(globalRoot, name));
  }
}

const { PNG } = requireGlobal("pngjs");

const rawArgs = process.argv.slice(2);
const opts = {
  nodeFileMap: null,
  figma: null,
  out: null,
  pageBbox: null, // {x,y,w,h} — explicit page extent, else computed from union
  partition: null, // partition-plan.json — apply per-section frame_origin offsets
  aspectTol: 0.08,
};

for (let i = 0; i < rawArgs.length; i++) {
  const a = rawArgs[i];
  if (a === "--node-file-map") opts.nodeFileMap = rawArgs[++i];
  else if (a === "--figma") opts.figma = rawArgs[++i];
  else if (a === "--out") opts.out = rawArgs[++i];
  else if (a === "--partition") opts.partition = rawArgs[++i];
  else if (a === "--aspect-tol") opts.aspectTol = parseFloat(rawArgs[++i]);
  else if (a === "--page-bbox") {
    const [x, y, w, h] = rawArgs[++i].split(",").map(Number);
    opts.pageBbox = { x, y, w, h };
  } else {
    console.error(`Error: unknown argument "${a}"`);
    process.exit(2);
  }
}

if (!opts.nodeFileMap || !opts.figma || !opts.out) {
  console.error(
    "Usage: node content-mask.js --node-file-map <map.json> --figma <figma.png> --out <content-mask.json> [--page-bbox x,y,w,h] [--partition <plan.json>] [--aspect-tol 0.08]"
  );
  process.exit(2);
}

// node_file_map may be the bare map, or wrapped in a checkpoint object.
function loadNodeFileMap(p) {
  const parsed = JSON.parse(fs.readFileSync(p, "utf8"));
  const map = parsed && parsed.node_file_map ? parsed.node_file_map : parsed;
  if (!map || typeof map !== "object" || Array.isArray(map)) {
    throw new Error("could not find a node_file_map object in the input");
  }
  return map;
}

// Optional: section frame_origin offsets keyed by section_id, to lift
// section-local bboxes into page-absolute space. (For a single-page build the
// map is already page-absolute and this is a no-op.)
function loadFrameOrigins(p) {
  if (!p) return null;
  const plan = JSON.parse(fs.readFileSync(p, "utf8"));
  const sections = plan.sections || plan.partition || [];
  const byId = {};
  for (const s of sections) {
    if (s && s.section_id && s.frame_origin) byId[s.section_id] = s.frame_origin;
  }
  return byId;
}

let map;
try {
  map = loadNodeFileMap(opts.nodeFileMap);
} catch (e) {
  console.error(`Error loading node_file_map: ${e.message}`);
  process.exit(2);
}

let frameOrigins = null;
try {
  frameOrigins = loadFrameOrigins(opts.partition);
} catch (e) {
  console.error(`Error loading partition plan: ${e.message}`);
  process.exit(2);
}

// Collect page-absolute bboxes (skipping null bboxes — utility nodes).
const entries = [];
for (const [nodeId, entry] of Object.entries(map)) {
  if (!entry || !entry.figma_bbox) continue;
  const b = entry.figma_bbox;
  if (
    typeof b.x !== "number" ||
    typeof b.y !== "number" ||
    typeof b.w !== "number" ||
    typeof b.h !== "number" ||
    b.w <= 0 ||
    b.h <= 0
  ) {
    continue;
  }
  let { x, y, w, h } = b;
  // Lift section-local coords to page space when a frame_origin is known.
  if (frameOrigins && entry.section_id && frameOrigins[entry.section_id]) {
    x += frameOrigins[entry.section_id].dx || 0;
    y += frameOrigins[entry.section_id].dy || 0;
  }
  entries.push({ label: entry.region_label || nodeId, x, y, w, h });
}

if (entries.length === 0) {
  console.error("Error: no usable figma_bbox entries in node_file_map (all null or invalid).");
  process.exit(3);
}

// Read the Figma screenshot pixel dimensions.
let img;
try {
  img = PNG.sync.read(fs.readFileSync(opts.figma));
} catch (e) {
  console.error(`Error reading figma screenshot: ${e.message}`);
  process.exit(2);
}
const imgW = img.width;
const imgH = img.height;

// Page extent: explicit, else the bounding union of all node bboxes.
let extent = opts.pageBbox;
if (!extent) {
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const e of entries) {
    minX = Math.min(minX, e.x);
    minY = Math.min(minY, e.y);
    maxX = Math.max(maxX, e.x + e.w);
    maxY = Math.max(maxY, e.y + e.h);
  }
  extent = { x: minX, y: minY, w: maxX - minX, h: maxY - minY };
}
if (extent.w <= 0 || extent.h <= 0) {
  console.error("Error: degenerate page extent.");
  process.exit(3);
}

const sx = imgW / extent.w;
const sy = imgH / extent.h;

// Aspect sanity: a tight node-screenshot has sx ≈ sy. A large mismatch means
// the screenshot is letterboxed / not framing the page → transform unreliable.
const aspectMismatch = Math.abs(sx - sy) / Math.max(sx, sy);
if (aspectMismatch > opts.aspectTol) {
  console.error(
    `Error: screenshot does not tightly frame the page (sx=${sx.toFixed(3)} vs sy=${sy.toFixed(3)}, ` +
    `mismatch ${(aspectMismatch * 100).toFixed(1)}% > ${(opts.aspectTol * 100).toFixed(0)}%). ` +
    `Fall back to the colour-threshold metric (run pixeldiff.js without --content).`
  );
  process.exit(4);
}

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

// Transform each bbox into pixel space and clamp to the image.
const regions = [];
const covered = new Uint8Array(imgW * imgH); // for an exact (de-duplicated) coverage count
for (const e of entries) {
  const x0 = clamp(Math.round((e.x - extent.x) * sx), 0, imgW);
  const y0 = clamp(Math.round((e.y - extent.y) * sy), 0, imgH);
  const x1 = clamp(Math.round((e.x + e.w - extent.x) * sx), 0, imgW);
  const y1 = clamp(Math.round((e.y + e.h - extent.y) * sy), 0, imgH);
  const w = x1 - x0;
  const h = y1 - y0;
  if (w < 1 || h < 1) continue;
  regions.push({ label: e.label, rect: { x: x0, y: y0, width: w, height: h } });
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) covered[y * imgW + x] = 1;
  }
}

if (regions.length === 0) {
  console.error("Error: all bboxes collapsed to sub-pixel rects after scaling.");
  process.exit(3);
}

let coveredCount = 0;
for (let i = 0; i < covered.length; i++) coveredCount += covered[i];
const coverage = coveredCount / (imgW * imgH);

const output = {
  regions,
  coverage: parseFloat(coverage.toFixed(4)),
  scale: { sx: parseFloat(sx.toFixed(4)), sy: parseFloat(sy.toFixed(4)) },
  extent,
  image: { width: imgW, height: imgH },
};

fs.writeFileSync(opts.out, JSON.stringify(output, null, 2));

console.log(`content-mask: ${regions.length} regions, coverage ${(coverage * 100).toFixed(1)}% of canvas`);
console.log(`scale: sx=${sx.toFixed(3)} sy=${sy.toFixed(3)} (image ${imgW}x${imgH}, extent ${extent.w}x${extent.h})`);
if (coverage > 0.7) {
  console.log(
    "note: coverage is high — these bboxes tile most of the page (coarse / section-level map). " +
    "A bbox denominator ≈ the whole canvas, so prefer the colour-threshold default (omit --content) for the global gate; " +
    "the per-region breakdown is still useful as a heatmap."
  );
}
console.log(`wrote: ${opts.out}`);
