#!/usr/bin/env node

/**
 * reconcile-sections.js — Plan-first cross-section reuse dedup gate for
 * /d2c-build's partition track (P-Emit barrier + P-Reconcile).
 *
 * After every section sub-agent emits its IR and halts at the pre-lock
 * barrier, the orchestrator runs this script. It does three jobs:
 *
 *   1. BARRIER GATE (all-or-abort) — every section named in partition-plan.json
 *      must have a component-match.json AND a `.barrier-reached` marker in its
 *      section run dir. If any planned section is missing either, exit non-zero
 *      (PSEC-SUBBUILD-FAILED). Reconciliation needs the COMPLETE global view —
 *      proceeding with survivors would silently break the one-source invariant.
 *
 *   2. CLUSTER — collect every node whose component-match chose "__NEW__"
 *      across all sections and cluster them CONSERVATIVELY by a structural
 *      signature (figma type + normalized name + the SET of structural token
 *      props, surface colours excluded). Two near-identical-but-structurally-
 *      different components never merge. A cluster spanning 2+ sections is a
 *      shared component to build once.
 *
 *   3. EMIT / APPLY —
 *      --write : write shared-components.json (the dedup plan) into the page
 *                run dir. Per-section visual variation (same structure, different
 *                surface context) is expressed as rule-13 wrappers, never a
 *                second copy of the component.
 *      --apply : after the orchestrator has BUILT each shared component once at
 *                its assigned source, rewrite each consuming section's
 *                component-match.json — flip chosen __NEW__ -> componentId and
 *                inject a synthesized, provenance-tagged candidate so a re-run of
 *                validate-ir.js passes (source now exists on disk).
 *
 * Usage:
 *   node reconcile-sections.js <page-run-dir> [--shared-dir <dir>] [--ext <ext>] [--write]
 *   node reconcile-sections.js <page-run-dir> --apply
 *
 * Exit codes:
 *   0 — ok, or skip (decision is build-direct / page-run-dir absent)
 *   1 — fail (barrier not satisfied, or an invariant broke)
 *   2 — CLI misuse
 *
 * Stdout (one key per line, machine-readable — mirrors validate-ir.js):
 *   reconcile-sections: ok | fail | skip
 *   sections: <N>
 *   new-nodes: <N>
 *   shared-clusters: <N>
 *   errors: <N>
 *   error: <message>
 *   ...
 *
 * Exports the pure helpers for tests.
 */

"use strict";

const fs = require("fs");
const path = require("path");

const BARRIER_MARKER = ".barrier-reached";
const DEFAULT_SHARED_DIR = "src/components/shared";
const DEFAULT_EXT = ".tsx";

// Token props that describe surface CONTEXT (which band a component sits on),
// not structure. Excluded from the structural signature so the same component
// on a light vs dark band clusters together (rule-13 wrapper), while a genuine
// structural difference (extra padding, an extra slot) stays separate.
const SURFACE_PROPS = new Set([
  "background",
  "background-color",
  "bg",
  "color",
  "text-color",
  "border-color",
]);

// ---------- pure helpers (exported for tests) ----------

function sectionDirName(sectionId) {
  // Figma node ids contain ':' which is unsafe as a path segment on Windows.
  // The orchestrator sanitizes the same way when it creates the section dirs.
  return String(sectionId).replace(/[^A-Za-z0-9_-]/g, "-");
}

function normalizeName(name) {
  return String(name || "")
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "")
    .replace(/(instance|copy)+$/g, "")
    .replace(/[0-9]+$/g, "");
}

function toPascalCase(name) {
  const cleaned = String(name || "")
    .replace(/(instance|copy)$/i, "")
    .replace(/[0-9]+$/g, "");
  const words = cleaned
    // split camelCase / PascalCase boundaries
    .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
    .split(/[^A-Za-z0-9]+/)
    .filter(Boolean);
  const pascal = words
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join("");
  if (!pascal) return "SharedComponent";
  // Ensure it starts with a letter (component_name pattern ^[A-Z][A-Za-z0-9]*$).
  return /^[A-Z]/.test(pascal) ? pascal : "C" + pascal;
}

function structuralSignature(figmaType, figmaName, tokenMapNode) {
  const props = tokenMapNode ? Object.keys(tokenMapNode) : [];
  const structuralProps = props
    .filter((p) => !SURFACE_PROPS.has(p))
    .sort();
  return [String(figmaType || ""), normalizeName(figmaName), structuralProps.join(",")].join("|");
}

function contextSignature(tokenMapNode) {
  if (!tokenMapNode) return "";
  const bg =
    tokenMapNode.background ??
    tokenMapNode["background-color"] ??
    tokenMapNode.bg ??
    "";
  const color = tokenMapNode.color ?? tokenMapNode["text-color"] ?? "";
  const width = tokenMapNode.width ?? "";
  return [bg, color, width].join("|");
}

/**
 * Collect every chosen:"__NEW__" node across all sections and group them by
 * structural signature.
 *
 * @param sections - [{ section_id, output_path, component_name, componentMatch, tokenMap }]
 * @returns { groups: Map<sig, Array<{section_id, node_id, figma_name, context}>>, newNodeCount }
 */
function collectNewNodes(sections) {
  const groups = new Map();
  let newNodeCount = 0;
  for (const sec of sections) {
    const nodes = (sec.componentMatch && sec.componentMatch.nodes) || {};
    const tmNodes = (sec.tokenMap && sec.tokenMap.nodes) || {};
    for (const [nodeId, node] of Object.entries(nodes)) {
      if (!node || node.chosen !== "__NEW__") continue;
      newNodeCount++;
      const tmNode = tmNodes[nodeId] || null;
      const sig = structuralSignature(node.figma_type, node.figma_name, tmNode);
      if (!groups.has(sig)) groups.set(sig, []);
      groups.get(sig).push({
        section_id: sec.section_id,
        node_id: nodeId,
        figma_name: node.figma_name,
        context: contextSignature(tmNode),
      });
    }
  }
  return { groups, newNodeCount };
}

/**
 * Turn the structural groups into shared-component clusters. Only groups
 * spanning 2+ distinct sections become shared components. component_id and
 * source are deterministically derived and disambiguated on collision so the
 * one-source invariant holds.
 *
 * @returns { clusters, errors }
 */
function buildClusters(groups, sectionsById, { sharedDir, ext }) {
  const errors = [];
  // Deterministic order: sort signatures so disambiguation indices are stable.
  const sigs = [...groups.keys()].sort();
  const usedComponentIds = new Map(); // baseName -> count
  const usedSources = new Set();
  const clusters = [];

  for (const sig of sigs) {
    const members = groups.get(sig);
    const sectionIds = new Set(members.map((m) => m.section_id));
    if (sectionIds.size < 2) continue; // not shared — section-local __NEW__

    const base = toPascalCase(members[0].figma_name);
    let componentId = base;
    const seen = usedComponentIds.get(base) || 0;
    if (seen > 0) componentId = `${base}${seen + 1}`;
    usedComponentIds.set(base, seen + 1);

    const source = path.posix.join(sharedDir, `${componentId}${ext}`);
    if (usedSources.has(source)) {
      errors.push(
        `duplicate source for shared component "${source}" — one-source invariant violated [P2R-SHARED-DUP-SOURCE]`
      );
      continue;
    }
    usedSources.add(source);

    const contexts = new Set(members.map((m) => m.context));
    const variation = contexts.size > 1 ? "wrapper" : "identical";

    const consumers = members.map((m) => {
      let wrapper_source = null;
      if (variation === "wrapper") {
        const sec = sectionsById[m.section_id];
        const dir = sec ? path.posix.dirname(sec.output_path) : sharedDir;
        const secName = (sec && sec.component_name) || sectionDirName(m.section_id);
        wrapper_source = path.posix.join(dir, "_components", `${secName}${componentId}${ext}`);
      }
      return { section_id: m.section_id, node_id: m.node_id, wrapper_source };
    });

    clusters.push({
      component_id: componentId,
      source,
      structural_signature: sig,
      variation,
      consumers,
    });
  }

  // Final one-source assertion across the whole set.
  const srcSeen = new Set();
  for (const c of clusters) {
    if (srcSeen.has(c.source)) {
      errors.push(
        `duplicate source for shared component "${c.source}" — one-source invariant violated [P2R-SHARED-DUP-SOURCE]`
      );
    }
    srcSeen.add(c.source);
  }

  return { clusters, errors };
}

/**
 * Build the synthesized, provenance-tagged candidate that replaces a __NEW__
 * choice once the shared component has been built. score 100 makes it the
 * highest candidate (so chosen===candidates[0] holds); reconciled_by_orchestrator
 * marks it synthetic so the reuse metric and validate-ir don't mistake it for a
 * human-confirmed pick.
 */
function synthesizedCandidate(componentId, source) {
  return {
    componentId,
    source,
    reasoning: "Shared component reconciled across sections — built once, reused.",
    score: 100,
    score_breakdown: { props_match: 50, usage_frequency: 25, alignment: 25 },
    reconciled_by_orchestrator: true,
  };
}

/**
 * Rewrite one section's component-match.json in memory per the shared-components
 * clusters. Returns { componentMatch, rewritten } where rewritten is the count
 * of nodes flipped. Pure — caller persists.
 */
function rewriteComponentMatch(componentMatch, sectionId, clusters) {
  let rewritten = 0;
  const cm = JSON.parse(JSON.stringify(componentMatch));
  for (const cluster of clusters) {
    for (const consumer of cluster.consumers) {
      if (consumer.section_id !== sectionId) continue;
      const node = cm.nodes && cm.nodes[consumer.node_id];
      if (!node || node.chosen !== "__NEW__") continue;
      const existing = Array.isArray(node.candidates) ? node.candidates : [];
      for (const c of existing) {
        if (!c.rejected_because || c.rejected_because.trim() === "") {
          c.rejected_because = "Superseded by orchestrator-reconciled shared component.";
        }
      }
      const synth = synthesizedCandidate(cluster.component_id, cluster.source);
      node.candidates = [synth, ...existing];
      node.chosen = cluster.component_id;
      node.chosen_reasoning = `Reconciled to shared component ${cluster.component_id} (built once, reused across sections).`;
      rewritten++;
    }
  }
  return { componentMatch: cm, rewritten };
}

// ---------- IO ----------

function readJson(p) {
  return JSON.parse(fs.readFileSync(p, "utf8"));
}

function atomicWrite(targetPath, content) {
  const dir = path.dirname(targetPath);
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
  const tmp = `${targetPath}.tmp.${process.pid}.${Date.now()}`;
  fs.writeFileSync(tmp, content);
  fs.renameSync(tmp, targetPath);
}

/**
 * Enumerate sections from partition-plan.json and load each section's IR.
 * Enforces the barrier gate. Returns { sections, missing }.
 */
function loadSections(pageRunDir, plan) {
  const sections = [];
  const missing = [];
  for (const sec of plan.sections || []) {
    const dir = path.join(pageRunDir, "sections", sectionDirName(sec.section_id));
    const cmPath = path.join(dir, "component-match.json");
    const marker = path.join(dir, BARRIER_MARKER);
    if (!fs.existsSync(cmPath) || !fs.existsSync(marker)) {
      missing.push({
        section_id: sec.section_id,
        no_component_match: !fs.existsSync(cmPath),
        no_marker: !fs.existsSync(marker),
      });
      continue;
    }
    const tmPath = path.join(dir, "token-map.json");
    sections.push({
      section_id: sec.section_id,
      output_path: sec.output_path,
      component_name: sec.component_name,
      dir,
      cmPath,
      componentMatch: readJson(cmPath),
      tokenMap: fs.existsSync(tmPath) ? readJson(tmPath) : { nodes: {} },
    });
  }
  return { sections, missing };
}

// ---------- CLI ----------

function parseArgs(argv) {
  const out = {
    pageRunDir: null,
    sharedDir: DEFAULT_SHARED_DIR,
    ext: DEFAULT_EXT,
    write: false,
    apply: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--shared-dir") out.sharedDir = argv[++i];
    else if (a === "--ext") out.ext = argv[++i];
    else if (a === "--write") out.write = true;
    else if (a === "--apply") out.apply = true;
    else if (!out.pageRunDir) out.pageRunDir = a;
    else return null;
  }
  if (!out.pageRunDir) return null;
  if (out.ext && !out.ext.startsWith(".")) out.ext = "." + out.ext;
  return out;
}

function emit(status, { sections = 0, newNodes = 0, clusters = 0, errors = [], extra = [] }) {
  console.log(`reconcile-sections: ${status}`);
  console.log(`sections: ${sections}`);
  console.log(`new-nodes: ${newNodes}`);
  console.log(`shared-clusters: ${clusters}`);
  for (const line of extra) console.log(line);
  console.log(`errors: ${errors.length}`);
  for (const e of errors) console.log(`error: ${e}`);
}

function main(argv = process.argv.slice(2)) {
  const args = parseArgs(argv);
  if (!args) {
    console.error(
      "usage: reconcile-sections.js <page-run-dir> [--shared-dir <dir>] [--ext <ext>] [--write | --apply]"
    );
    return 2;
  }

  if (!fs.existsSync(args.pageRunDir)) {
    emit("skip", { extra: ["reason: page-run-dir not found"] });
    return 0;
  }
  const planPath = path.join(args.pageRunDir, "partition-plan.json");
  if (!fs.existsSync(planPath)) {
    emit("fail", { errors: ["partition-plan.json not found in page-run-dir"] });
    return 1;
  }

  let plan;
  try {
    plan = readJson(planPath);
  } catch (e) {
    emit("fail", { errors: [`partition-plan.json parse error: ${e.message}`] });
    return 1;
  }

  if (plan.decision === "build-direct") {
    emit("skip", { extra: ["reason: decision is build-direct (no sections to reconcile)"] });
    return 0;
  }

  // ----- barrier gate -----
  const { sections, missing } = loadSections(args.pageRunDir, plan);
  if (missing.length > 0) {
    const errors = missing.map((m) => {
      const why = [];
      if (m.no_component_match) why.push("no component-match.json");
      if (m.no_marker) why.push("not at barrier (no .barrier-reached)");
      return `section "${m.section_id}": ${why.join(" + ")} [PSEC-SUBBUILD-FAILED]`;
    });
    emit("fail", { sections: sections.length, errors });
    return 1;
  }

  const sectionsById = {};
  for (const s of sections) sectionsById[s.section_id] = s;

  // ----- cluster -----
  const { groups, newNodeCount } = collectNewNodes(sections);
  const { clusters, errors: clusterErrors } = buildClusters(groups, sectionsById, {
    sharedDir: args.sharedDir,
    ext: args.ext,
  });

  if (clusterErrors.length > 0) {
    emit("fail", {
      sections: sections.length,
      newNodes: newNodeCount,
      clusters: clusters.length,
      errors: clusterErrors,
    });
    return 1;
  }

  // ----- apply mode: rewrite each consuming section's component-match.json -----
  if (args.apply) {
    const sharedPath = path.join(args.pageRunDir, "shared-components.json");
    if (!fs.existsSync(sharedPath)) {
      emit("fail", {
        sections: sections.length,
        newNodes: newNodeCount,
        errors: ["shared-components.json not found — run with --write before --apply"],
      });
      return 1;
    }
    const shared = readJson(sharedPath);
    const applyErrors = [];
    // Every cluster source must exist on disk (built once by the orchestrator).
    for (const c of shared.clusters || []) {
      if (!fs.existsSync(c.source)) {
        applyErrors.push(
          `shared component source "${c.source}" does not exist on disk — build it before --apply [PSEC-SUBBUILD-FAILED]`
        );
      }
    }
    if (applyErrors.length > 0) {
      emit("fail", {
        sections: sections.length,
        newNodes: newNodeCount,
        clusters: (shared.clusters || []).length,
        errors: applyErrors,
      });
      return 1;
    }
    const extra = [];
    for (const sec of sections) {
      const { componentMatch, rewritten } = rewriteComponentMatch(
        sec.componentMatch,
        sec.section_id,
        shared.clusters || []
      );
      if (rewritten > 0) {
        atomicWrite(sec.cmPath, JSON.stringify(componentMatch, null, 2));
        extra.push(`rewrote: ${sec.section_id} (${rewritten} node${rewritten === 1 ? "" : "s"})`);
      }
    }
    emit("ok", {
      sections: sections.length,
      newNodes: newNodeCount,
      clusters: (shared.clusters || []).length,
      extra,
    });
    return 0;
  }

  // ----- plan mode: emit shared-components.json -----
  const sharedComponents = {
    schema_version: 1,
    generated_at: new Date().toISOString(),
    clusters,
  };
  const extra = [];
  if (args.write) {
    const outPath = path.join(args.pageRunDir, "shared-components.json");
    atomicWrite(outPath, JSON.stringify(sharedComponents, null, 2));
    extra.push(`wrote: ${outPath}`);
  }
  for (const c of clusters) {
    extra.push(
      `cluster: ${c.component_id} -> ${c.source} (${c.variation}, ${c.consumers.length} consumers)`
    );
  }
  emit("ok", {
    sections: sections.length,
    newNodes: newNodeCount,
    clusters: clusters.length,
    extra,
  });
  return 0;
}

if (require.main === module) {
  process.exit(main());
}

module.exports = {
  main,
  sectionDirName,
  normalizeName,
  toPascalCase,
  structuralSignature,
  contextSignature,
  collectNewNodes,
  buildClusters,
  synthesizedCandidate,
  rewriteComponentMatch,
  BARRIER_MARKER,
  DEFAULT_SHARED_DIR,
  DEFAULT_EXT,
};
