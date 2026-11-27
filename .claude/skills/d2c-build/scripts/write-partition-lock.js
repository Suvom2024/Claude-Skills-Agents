#!/usr/bin/env node

/**
 * write-partition-lock.js — Emit / verify partition-decisions-lock.json for
 * /d2c-build's partition track. Mirrors d2c-build-flow/scripts/write-flow-lock.js:
 * deterministic, atomic (tmp + rename), with a --verify-lock mode for resume.
 *
 * The lock is the SINGLE source of resume truth for a partitioned build. It is
 * written twice:
 *   - at P-Freeze (reconciled:false) to freeze the partition plan + per-section
 *     output paths before any sub-agent runs;
 *   - at the END of P-Reconcile (reconciled:true), LAST and atomically, after
 *     every section's IR has been rewritten + re-validated + locked, recording a
 *     content hash of each section's component-match.json and of
 *     shared-components.json. On resume the orchestrator reads this lock FIRST:
 *     when reconciled:true it MUST NOT let a section re-run Phase 2 (which would
 *     silently undo the dedup) — instead --verify-lock re-hashes and STOPS on any
 *     drift (P2R-RECONCILE-REVALIDATE).
 *
 * Usage:
 *   node write-partition-lock.js <partition-plan-path> [--out <lock-path>]
 *        [--locked-at <iso>] [--sections-dir <dir>] [--shared <shared-path>] [--reconciled]
 *
 *   node write-partition-lock.js --verify-lock <lock-path>
 *        --partition-plan <path> [--sections-dir <dir>] [--shared <shared-path>]
 *
 * Defaults:
 *   --out          <partition-plan-dir>/partition-decisions-lock.json
 *   --locked-at    current ISO 8601 timestamp
 *   --sections-dir <partition-plan-dir>/sections
 *
 * Exit codes:
 *   0 — lock written (default) / lock verified clean (--verify-lock)
 *   1 — input missing/unparseable, build failure, or verify drift
 *   2 — CLI misuse
 *
 * Exports buildPartitionLock / readPartitionLock / verifyPartitionLock / sha256Hex.
 */

"use strict";

const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const SCHEMA_VERSION = 1;
const BUILD_KIND = "partition";

function isoNow() {
  return new Date().toISOString();
}

function sha256Hex(buffer) {
  return crypto.createHash("sha256").update(buffer).digest("hex");
}

function sectionDirName(sectionId) {
  return String(sectionId).replace(/[^A-Za-z0-9_-]/g, "-");
}

function hashFileIfExists(p) {
  if (!p || !fs.existsSync(p)) return null;
  return sha256Hex(fs.readFileSync(p));
}

/**
 * Build the lock object. Deterministic: same plan + same lockedAt + same
 * on-disk section/shared hashes -> byte-identical output.
 *
 * @param plan - parsed partition-plan.json
 * @param opts.lockedAt
 * @param opts.partitionPlanHash - sha256 hex of the raw partition-plan.json bytes
 * @param opts.reconciled - whether P-Reconcile has completed
 * @param opts.sharedComponentsHash - sha256 of shared-components.json (when reconciled)
 * @param opts.sectionHashes - { section_id: sha256|null } of each component-match.json
 */
function buildPartitionLock(plan, opts = {}) {
  if (!plan || typeof plan !== "object") {
    throw new Error("partition-plan must be a parsed JSON object");
  }
  const {
    lockedAt = isoNow(),
    partitionPlanHash,
    reconciled = false,
    sharedComponentsHash = null,
    sectionHashes = {},
  } = opts;
  if (!partitionPlanHash || !/^[a-f0-9]{64}$/.test(partitionPlanHash)) {
    throw new Error("partitionPlanHash must be a 64-char SHA-256 hex string");
  }

  const sections = {};
  for (const sec of plan.sections || []) {
    const id = sec.section_id;
    sections[id] = {
      output_path: sec.output_path,
      status: reconciled ? "reconciled" : "planned",
      component_match_hash: sectionHashes[id] ?? null,
    };
  }

  return {
    schema_version: SCHEMA_VERSION,
    build_kind: BUILD_KIND,
    locked_at: lockedAt,
    decision: plan.decision,
    partition_plan_hash: partitionPlanHash,
    reconciled,
    shared_components_hash: reconciled ? sharedComponentsHash : null,
    sections,
  };
}

function readPartitionLock(lockPath) {
  if (!fs.existsSync(lockPath)) {
    throw new Error(`partition-decisions-lock not found at ${lockPath}`);
  }
  return JSON.parse(fs.readFileSync(lockPath, "utf8"));
}

/**
 * Compare a lock against freshly recomputed hashes. Returns { ok, mismatches }.
 * `recomputed` = { partitionPlanHash, sharedComponentsHash, sectionHashes }.
 */
function verifyPartitionLock(lock, recomputed) {
  const mismatches = [];
  if (lock.partition_plan_hash !== recomputed.partitionPlanHash) {
    mismatches.push(
      "partition-plan.json changed since the lock was written (hash mismatch) [P1.7-TOKEN-DRIFT]"
    );
  }
  if (lock.reconciled) {
    if (lock.shared_components_hash !== recomputed.sharedComponentsHash) {
      mismatches.push(
        "shared-components.json changed since reconciliation (hash mismatch) [P2R-RECONCILE-REVALIDATE]"
      );
    }
    for (const [id, entry] of Object.entries(lock.sections || {})) {
      const fresh = recomputed.sectionHashes ? recomputed.sectionHashes[id] : undefined;
      if (entry.component_match_hash && fresh !== entry.component_match_hash) {
        mismatches.push(
          `section "${id}" component-match.json changed since reconciliation — re-running Phase 2 would silently undo the dedup [P2R-RECONCILE-REVALIDATE]`
        );
      }
    }
  }
  return { ok: mismatches.length === 0, mismatches };
}

function atomicWrite(targetPath, content) {
  const dir = path.dirname(targetPath);
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
  const tmp = `${targetPath}.tmp.${process.pid}.${Date.now()}`;
  fs.writeFileSync(tmp, content);
  fs.renameSync(tmp, targetPath);
}

function collectSectionHashes(plan, sectionsDir) {
  const hashes = {};
  for (const sec of plan.sections || []) {
    const cmPath = path.join(sectionsDir, sectionDirName(sec.section_id), "component-match.json");
    hashes[sec.section_id] = hashFileIfExists(cmPath);
  }
  return hashes;
}

// ---------- CLI ----------

function parseArgs(argv) {
  const out = {
    verify: false,
    lockPath: null,
    planPath: null,
    outPath: null,
    lockedAt: null,
    sectionsDir: null,
    sharedPath: null,
    reconciled: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--verify-lock") {
      out.verify = true;
      out.lockPath = argv[++i];
    } else if (a === "--partition-plan") out.planPath = argv[++i];
    else if (a === "--out") out.outPath = argv[++i];
    else if (a === "--locked-at") out.lockedAt = argv[++i];
    else if (a === "--sections-dir") out.sectionsDir = argv[++i];
    else if (a === "--shared") out.sharedPath = argv[++i];
    else if (a === "--reconciled") out.reconciled = true;
    else if (!out.verify && !out.planPath && !out.planPathPositional) {
      out.planPathPositional = a;
    } else {
      return null;
    }
  }
  // default-mode positional partition-plan path
  if (!out.verify && !out.planPath && out.planPathPositional) {
    out.planPath = out.planPathPositional;
  }
  if (out.verify && (!out.lockPath || !out.planPath)) return null;
  if (!out.verify && !out.planPath) return null;
  return out;
}

function main(argv = process.argv.slice(2)) {
  const args = parseArgs(argv);
  if (!args) {
    console.error(
      "usage: write-partition-lock.js <partition-plan-path> [--out <p>] [--locked-at <iso>] [--sections-dir <d>] [--shared <p>] [--reconciled]\n" +
        "       write-partition-lock.js --verify-lock <lock-path> --partition-plan <p> [--sections-dir <d>] [--shared <p>]"
    );
    return 2;
  }

  let planRaw, plan;
  try {
    planRaw = fs.readFileSync(args.planPath);
    plan = JSON.parse(planRaw.toString("utf8"));
  } catch (e) {
    console.error(`error: could not read/parse partition-plan: ${e.message}`);
    return 1;
  }
  const partitionPlanHash = sha256Hex(planRaw);
  const sectionsDir =
    args.sectionsDir || path.join(path.dirname(args.planPath), "sections");

  if (args.verify) {
    let lock;
    try {
      lock = readPartitionLock(args.lockPath);
    } catch (e) {
      console.error(`error: ${e.message}`);
      return 1;
    }
    const recomputed = {
      partitionPlanHash,
      sharedComponentsHash: hashFileIfExists(args.sharedPath),
      sectionHashes: collectSectionHashes(plan, sectionsDir),
    };
    const { ok, mismatches } = verifyPartitionLock(lock, recomputed);
    console.log(`verify-partition-lock: ${ok ? "ok" : "fail"}`);
    console.log(`mismatches: ${mismatches.length}`);
    for (const m of mismatches) console.log(`error: ${m}`);
    return ok ? 0 : 1;
  }

  const sharedComponentsHash = hashFileIfExists(args.sharedPath);
  const sectionHashes = collectSectionHashes(plan, sectionsDir);
  let lock;
  try {
    lock = buildPartitionLock(plan, {
      lockedAt: args.lockedAt ?? isoNow(),
      partitionPlanHash,
      reconciled: args.reconciled,
      sharedComponentsHash,
      sectionHashes,
    });
  } catch (e) {
    console.error(`error: could not build lock: ${e.message}`);
    return 1;
  }

  const outPath =
    args.outPath ??
    path.join(path.dirname(args.planPath), "partition-decisions-lock.json");
  atomicWrite(outPath, JSON.stringify(lock, null, 2));
  console.log(path.resolve(outPath));
  return 0;
}

if (require.main === module) {
  process.exit(main());
}

module.exports = {
  buildPartitionLock,
  readPartitionLock,
  verifyPartitionLock,
  sha256Hex,
  sectionDirName,
  SCHEMA_VERSION,
  BUILD_KIND,
};
