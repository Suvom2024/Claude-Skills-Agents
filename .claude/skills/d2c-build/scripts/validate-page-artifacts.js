#!/usr/bin/env node

/**
 * validate-page-artifacts.js — Two-layer validator for the three PARENT
 * artifacts of /d2c-build's partition track:
 *   partition-plan.json    (§1.6 decision + derived sections)
 *   page-layout.json       (section composition — present for a partition)
 *   shared-components.json  (cross-section dedup — present after P-Reconcile)
 *
 * Layer 1 (structural) reuses validate-ir.js's inlined draft-07 subset against
 * each artifact's co-located schema. Layer 2 (semantic) enforces the invariants
 * no JSON Schema can express: pairwise-disjoint section output paths, non-
 * overlapping section rectangles, per-section budget headroom, deterministic
 * page-layout ordering by frame_origin, the one-source-per-shared-component
 * invariant, and that shared components live outside every section subtree.
 *
 * Usage:
 *   node validate-page-artifacts.js <page-run-dir> [--tokens <path>]
 *
 * Exit codes:
 *   0 — ok or skip (page-run-dir / partition-plan.json absent)
 *   1 — fail
 *   2 — CLI misuse
 *
 * Stdout (mirrors validate-ir.js):
 *   validate-page-artifacts: ok | fail | skip
 *   artifacts: <N>
 *   sections: <N>
 *   clusters: <N>
 *   errors: <N>
 *   error: <message>
 */

"use strict";

const fs = require("fs");
const path = require("path");
const {
  validateSchema,
  loadTokens,
  flattenTokens,
} = require("./validate-ir.js");

const ARTIFACTS = [
  { key: "plan", filename: "partition-plan.json", schema: "partition-plan.schema.json", required: true },
  { key: "pageLayout", filename: "page-layout.json", schema: "page-layout.schema.json", optional: true },
  { key: "shared", filename: "shared-components.json", schema: "shared-components.schema.json", optional: true },
];

// ---------- Layer 2 helpers ----------

function normPath(p) {
  return String(p || "").replace(/\\/g, "/").replace(/^\.\//, "").replace(/\/+$/, "");
}

/** Two output paths conflict when one is an ancestor-or-equal of the other. */
function pathsConflict(a, b) {
  const sa = normPath(a).split("/");
  const sb = normPath(b).split("/");
  const n = Math.min(sa.length, sb.length);
  for (let i = 0; i < n; i++) {
    if (sa[i] !== sb[i]) return false; // diverge → disjoint subtrees
  }
  return true; // one is a prefix of the other (or equal)
}

/** Is path `child` inside (or equal to) directory/subtree `ancestor`? */
function isInside(child, ancestor) {
  const sc = normPath(child).split("/");
  const sa = normPath(ancestor).split("/");
  if (sa.length > sc.length) return false;
  for (let i = 0; i < sa.length; i++) {
    if (sa[i] !== sc[i]) return false;
  }
  return true;
}

function rectsOverlap(a, b) {
  return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}

function expectedOrder(sections, direction) {
  const axis = direction === "row" || direction === "wrap" ? "dx" : "dy";
  return [...sections]
    .sort((s1, s2) => {
      const d = s1.frame_origin[axis] - s2.frame_origin[axis];
      if (d !== 0) return d;
      return String(s1.section_id).localeCompare(String(s2.section_id));
    })
    .map((s) => s.section_id);
}

function validatePartitionPlanSemantic(plan) {
  const errors = [];
  const sections = plan.sections || [];

  if (plan.decision === "build-direct") {
    if (sections.length > 0) {
      errors.push(
        "partition-plan.json:sections — must be empty when decision is 'build-direct'"
      );
    }
    if (plan.derivation_source !== "single") {
      errors.push(
        `partition-plan.json:derivation_source — must be 'single' for build-direct (got '${plan.derivation_source}')`
      );
    }
    return errors;
  }

  // decision === "partition"
  if (sections.length < 2) {
    errors.push(
      `partition-plan.json:sections — a partition needs 2+ sections; a 1-section split collapses to build-direct (got ${sections.length}) [P1.6-PARTITION-UNDECIDABLE]`
    );
  }
  if (plan.derivation_source === "single") {
    errors.push(
      "partition-plan.json:derivation_source — must not be 'single' for a partition"
    );
  }
  if (plan.page_layout_ref === null || plan.page_layout_ref === undefined) {
    errors.push(
      "partition-plan.json:page_layout_ref — required (non-null) for a partition decision"
    );
  }

  // unique section ids
  const ids = sections.map((s) => s.section_id);
  const dupId = ids.find((id, i) => ids.indexOf(id) !== i);
  if (dupId) {
    errors.push(`partition-plan.json:sections — duplicate section_id "${dupId}"`);
  }

  // budget headroom
  const headroom = plan.budget && plan.budget.per_section_headroom;
  for (const s of sections) {
    if (typeof headroom === "number" && s.budget_estimate > headroom) {
      errors.push(
        `partition-plan.json:sections — section "${s.section_id}" budget_estimate ${s.budget_estimate} exceeds per_section_headroom ${headroom}; subdivide it further [P1.6-SECTION-TOO-DEEP]`
      );
    }
  }

  // pairwise disjoint output paths
  for (let i = 0; i < sections.length; i++) {
    for (let j = i + 1; j < sections.length; j++) {
      if (pathsConflict(sections[i].output_path, sections[j].output_path)) {
        errors.push(
          `partition-plan.json:sections — output_path collision: "${sections[i].output_path}" (${sections[i].section_id}) overlaps "${sections[j].output_path}" (${sections[j].section_id}) [P1.7-PATH-COLLISION]`
        );
      }
    }
  }

  // pairwise non-overlapping rectangles
  for (let i = 0; i < sections.length; i++) {
    for (let j = i + 1; j < sections.length; j++) {
      if (rectsOverlap(sections[i].bbox, sections[j].bbox)) {
        errors.push(
          `partition-plan.json:sections — section bboxes overlap: "${sections[i].section_id}" and "${sections[j].section_id}"; the cut is not on a clean gutter [P1.6-OVERLAP-NO-CLEAN-CUT]`
        );
      }
    }
  }

  // chrome ids unique
  const chrome = plan.chrome || [];
  const cIds = chrome.map((c) => c.chrome_id);
  const dupChrome = cIds.find((id, i) => cIds.indexOf(id) !== i);
  if (dupChrome) {
    errors.push(`partition-plan.json:chrome — duplicate chrome_id "${dupChrome}"`);
  }

  return errors;
}

function validatePageLayoutSemantic(plan, pageLayout, validTokenPaths) {
  const errors = [];
  const sections = plan.sections || [];
  const sectionIds = new Set(sections.map((s) => s.section_id));
  const regions = (pageLayout.root && pageLayout.root.regions) || [];

  // regions must be a permutation of section ids
  for (const rid of regions) {
    if (!sectionIds.has(rid)) {
      errors.push(
        `page-layout.json:root.regions — region "${rid}" is not a section_id in partition-plan [PMERGE-INCOHERENT]`
      );
    }
  }
  for (const id of sectionIds) {
    if (!regions.includes(id)) {
      errors.push(
        `page-layout.json:root.regions — section "${id}" is missing from the page composition [PMERGE-INCOHERENT]`
      );
    }
  }
  const dupRegion = regions.find((r, i) => regions.indexOf(r) !== i);
  if (dupRegion) {
    errors.push(`page-layout.json:root.regions — duplicate region "${dupRegion}"`);
  }

  // deterministic order by frame_origin
  if (regions.length === sections.length && !dupRegion) {
    const expected = expectedOrder(sections, pageLayout.root.direction);
    if (expected.join(",") !== regions.join(",")) {
      errors.push(
        `page-layout.json:root.regions — order [${regions.join(", ")}] does not match the deterministic ${pageLayout.root.direction === "row" || pageLayout.root.direction === "wrap" ? "dx" : "dy"}-ascending order [${expected.join(", ")}] [PMERGE-INCOHERENT]`
      );
    }
  }

  // token refs resolve (only when a token set is available)
  if (validTokenPaths) {
    if (pageLayout.root.gap && !validTokenPaths.has(pageLayout.root.gap)) {
      errors.push(
        `page-layout.json:root.gap — unknown token reference "${pageLayout.root.gap}"`
      );
    }
    for (const g of pageLayout.inter_section_gaps || []) {
      if (g.gap && !validTokenPaths.has(g.gap)) {
        errors.push(
          `page-layout.json:inter_section_gaps — unknown token reference "${g.gap}"`
        );
      }
      for (const sid of g.between || []) {
        if (!sectionIds.has(sid)) {
          errors.push(
            `page-layout.json:inter_section_gaps.between — "${sid}" is not a section_id [PMERGE-INCOHERENT]`
          );
        }
      }
    }
  }

  // chrome regions referenced must exist in partition-plan.chrome
  const chromeIds = new Set((plan.chrome || []).map((c) => c.chrome_id));
  for (const cid of pageLayout.chrome_regions || []) {
    if (!chromeIds.has(cid)) {
      errors.push(
        `page-layout.json:chrome_regions — "${cid}" is not declared in partition-plan.chrome [PMERGE-INCOHERENT]`
      );
    }
  }

  return errors;
}

function validateSharedSemantic(plan, shared) {
  const errors = [];
  const sections = plan.sections || [];
  const sectionIds = new Set(sections.map((s) => s.section_id));
  const clusters = shared.clusters || [];

  const sources = new Set();
  const componentIds = new Set();
  for (const c of clusters) {
    // one-source invariant
    if (sources.has(c.source)) {
      errors.push(
        `shared-components.json:clusters — duplicate source "${c.source}"; exactly one source per shared component [P2R-SHARED-DUP-SOURCE]`
      );
    }
    sources.add(c.source);
    if (componentIds.has(c.component_id)) {
      errors.push(
        `shared-components.json:clusters — duplicate component_id "${c.component_id}" [P2R-SHARED-DUP-SOURCE]`
      );
    }
    componentIds.add(c.component_id);

    // a shared cluster must span 2+ distinct sections
    const consumerSections = new Set((c.consumers || []).map((x) => x.section_id));
    if (consumerSections.size < 2) {
      errors.push(
        `shared-components.json:clusters — "${c.component_id}" is shared across fewer than 2 sections; it is section-local, not shared [P2R-FALSE-MERGE]`
      );
    }
    for (const con of c.consumers || []) {
      if (!sectionIds.has(con.section_id)) {
        errors.push(
          `shared-components.json:clusters — consumer section "${con.section_id}" of "${c.component_id}" is not in partition-plan`
        );
      }
      // variation/wrapper coherence
      if (c.variation === "wrapper" && !con.wrapper_source) {
        errors.push(
          `shared-components.json:clusters — "${c.component_id}" has variation 'wrapper' but consumer ${con.section_id}/${con.node_id} has no wrapper_source`
        );
      }
      if (c.variation === "identical" && con.wrapper_source) {
        errors.push(
          `shared-components.json:clusters — "${c.component_id}" has variation 'identical' but consumer ${con.section_id}/${con.node_id} declares a wrapper_source`
        );
      }
    }

    // shared component source must live OUTSIDE every section subtree
    for (const s of sections) {
      if (isInside(c.source, s.output_path)) {
        errors.push(
          `shared-components.json:clusters — shared source "${c.source}" is inside section "${s.section_id}" subtree (${s.output_path}); shared components live outside any section [P2R-SHARED-DUP-SOURCE]`
        );
      }
    }
  }

  return errors;
}

// ---------- CLI ----------

function parseArgs(argv) {
  const out = { pageRunDir: null, tokensPath: null };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--tokens") out.tokensPath = argv[++i];
    else if (!out.pageRunDir) out.pageRunDir = argv[i];
    else return null;
  }
  return out.pageRunDir ? out : null;
}

function main(argv = process.argv.slice(2)) {
  const args = parseArgs(argv);
  if (!args) {
    console.error("usage: validate-page-artifacts.js <page-run-dir> [--tokens <path>]");
    return 2;
  }

  if (!fs.existsSync(args.pageRunDir)) {
    console.log("validate-page-artifacts: skip");
    console.log("reason: page-run-dir not found");
    return 0;
  }
  const planPath = path.join(args.pageRunDir, "partition-plan.json");
  if (!fs.existsSync(planPath)) {
    console.log("validate-page-artifacts: skip");
    console.log("reason: partition-plan.json not found");
    return 0;
  }

  const schemasDir = path.join(__dirname, "..", "schemas");
  const errors = [];
  const loaded = {};

  // Layer 1: structural validation per present artifact.
  for (const { key, filename, schema: schemaFile, required } of ARTIFACTS) {
    const filePath = path.join(args.pageRunDir, filename);
    if (!fs.existsSync(filePath)) {
      if (required) errors.push(`${filename}: file not found in page-run-dir`);
      loaded[key] = null;
      continue;
    }
    let data;
    try {
      data = JSON.parse(fs.readFileSync(filePath, "utf8"));
    } catch (e) {
      errors.push(`${filename}: JSON parse error: ${e.message}`);
      loaded[key] = null;
      continue;
    }
    loaded[key] = data;
    const schemaPath = path.join(schemasDir, schemaFile);
    if (!fs.existsSync(schemaPath)) {
      errors.push(`${filename}: schema ${schemaFile} not found`);
      continue;
    }
    const schema = JSON.parse(fs.readFileSync(schemaPath, "utf8"));
    for (const err of validateSchema(schema, data, "", schema)) {
      errors.push(`${filename}:${err}`);
    }
  }

  let sectionCount = 0;
  let clusterCount = 0;

  if (loaded.plan && errors.length === 0) {
    sectionCount = (loaded.plan.sections || []).length;

    // tokens (optional — gap resolution only when available)
    let validTokenPaths = null;
    const tokensPath =
      args.tokensPath || path.join(".claude", "d2c", "design-tokens.json");
    if (fs.existsSync(tokensPath)) {
      try {
        validTokenPaths = flattenTokens(loadTokens(tokensPath));
      } catch (_e) {
        validTokenPaths = null;
      }
    }

    errors.push(...validatePartitionPlanSemantic(loaded.plan));

    if (loaded.plan.decision === "partition") {
      if (!loaded.pageLayout) {
        errors.push(
          "page-layout.json: required for a partition decision but not found in page-run-dir [PMERGE-INCOHERENT]"
        );
      } else {
        errors.push(
          ...validatePageLayoutSemantic(loaded.plan, loaded.pageLayout, validTokenPaths)
        );
      }
    }

    if (loaded.shared) {
      clusterCount = (loaded.shared.clusters || []).length;
      errors.push(...validateSharedSemantic(loaded.plan, loaded.shared));
    }
  }

  const artifactCount = ARTIFACTS.filter(({ key }) => loaded[key] !== null).length;
  const status = errors.length === 0 ? "ok" : "fail";
  console.log(`validate-page-artifacts: ${status}`);
  console.log(`artifacts: ${artifactCount}`);
  console.log(`sections: ${sectionCount}`);
  console.log(`clusters: ${clusterCount}`);
  console.log(`errors: ${errors.length}`);
  for (const e of errors) console.log(`error: ${e}`);
  return errors.length === 0 ? 0 : 1;
}

if (require.main === module) {
  process.exit(main());
}

module.exports = {
  main,
  parseArgs,
  pathsConflict,
  isInside,
  rectsOverlap,
  expectedOrder,
  validatePartitionPlanSemantic,
  validatePageLayoutSemantic,
  validateSharedSemantic,
};
