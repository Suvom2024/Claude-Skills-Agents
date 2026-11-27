#!/usr/bin/env python3
"""
Solution Master 写作 session 状态机 + 完成门禁（machine gate）。

为什么存在：solution-master 的"方案是否写完"过去只靠 SKILL.md 的 prompt 铁律
（<HARD-GATE> / 红线）约束，没有任何机器可校验的状态。模型一旦"想快点交付"就能
合理化跳过逐章审查、直接渲染成果物。本脚本把每章状态写进项目内 JSON，并把
verify-complete 门禁焊进 assemble / docx 的成果物生成路径——未完成即 BLOCK，
无法被合理化绕过。

配套：docx_writer.py 在渲染 output/ 下的最终成果物时会 import 本模块的
find_session / evaluate_session 校验 session；未完成则拒绝生成（除非 --force）。

状态机（每章顺序推进，不可跳级）：
    PENDING -> DRAFTED -> SPEC_PASS -> QUALITY_PASS
    （QUALITY_PASS = 两道审查都通过 = 该章完成；DONE 为其别名）

子命令：
    init            从计划种子化 session（写入每章 PENDING）
    mark            记录某章的状态推进（drafted / spec-pass / quality-pass）
    status          打印进度表
    verify-complete 全部章节完成且草稿文件存在则退出 0，否则退出 2（BLOCKED）
    assemble        先 verify-complete，再按序拼接草稿 + 重写图片路径 -> output/*.md

仅用标准库，无第三方依赖。
"""

import argparse
import datetime
import json
import os
import sys
from pathlib import Path

# ── 状态定义 ──────────────────────────────────────

# 顺序推进的状态；索引即推进顺序，不可跳级（--force 除外）
STATE_ORDER = ["PENDING", "DRAFTED", "SPEC_PASS", "QUALITY_PASS"]
# 完成 = 两道审查都过。DONE 作为 QUALITY_PASS 的历史别名一并接受
COMPLETE_STATES = {"QUALITY_PASS", "DONE"}

# mark 子命令的用户友好检查点名 -> 内部状态
CHECKPOINT_TO_STATE = {
    "drafted": "DRAFTED",
    "spec-pass": "SPEC_PASS",
    "quality-pass": "QUALITY_PASS",
    "done": "QUALITY_PASS",  # 别名
}

SCHEMA_VERSION = 1
DEFAULT_REL_PATH = Path("docs/specs/writing_session.json")


# ── session 定位与读写 ─────────────────────────────

def default_session_path(cwd=None):
    base = Path(cwd) if cwd else Path.cwd()
    return base / DEFAULT_REL_PATH


def find_session(hint_path=None):
    """定位 session 文件。返回 Path 或 None（未找到）。

    查找顺序：
      1. 环境变量 SM_WRITING_SESSION
      2. 从 hint_path（如成果物输出路径）所在目录向上逐层找 docs/specs/writing_session.json
      3. 从 cwd 向上逐层找
    """
    env = os.environ.get("SM_WRITING_SESSION")
    if env:
        p = Path(env)
        return p if p.exists() else None

    starts = []
    if hint_path:
        hp = Path(hint_path).resolve()
        starts.append(hp if hp.is_dir() else hp.parent)
    starts.append(Path.cwd())

    for start in starts:
        cur = start
        while True:
            candidate = cur / DEFAULT_REL_PATH
            if candidate.exists():
                return candidate
            if cur.parent == cur:
                break
            cur = cur.parent
    return None


def load_session(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_session(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


# ── 完成度评估（供 docx_writer.py import 复用）───────

def evaluate_session(data, project_root):
    """评估 session 完成度。返回 dict：
        {ok: bool, total, complete, pending: [{id,title,state,reasons:[...]}]}
    未完成的原因包括：状态未达 QUALITY_PASS、草稿文件缺失或为空。
    """
    root = Path(project_root)
    chapters = data.get("chapters", [])
    pending = []
    complete = 0
    for ch in chapters:
        reasons = []
        state = ch.get("state", "PENDING")
        if state not in COMPLETE_STATES:
            reasons.append(f"状态={state}（需两道审查通过 QUALITY_PASS）")
        draft_rel = ch.get("draft_file")
        if draft_rel:
            draft_abs = (root / draft_rel)
            if not draft_abs.exists():
                reasons.append(f"草稿文件缺失：{draft_rel}")
            elif draft_abs.stat().st_size == 0:
                reasons.append(f"草稿文件为空：{draft_rel}")
        else:
            reasons.append("未记录草稿文件路径")

        if reasons:
            pending.append({
                "id": ch.get("id"),
                "title": ch.get("title", ""),
                "state": state,
                "reasons": reasons,
            })
        else:
            complete += 1

    return {
        "ok": len(pending) == 0 and len(chapters) > 0,
        "total": len(chapters),
        "complete": complete,
        "pending": pending,
        "solution_name": data.get("solution_name", ""),
    }


def format_report(result):
    lines = []
    lines.append(f"方案：{result.get('solution_name') or '(未命名)'}")
    lines.append(f"进度：{result['complete']}/{result['total']} 章完成")
    if result["ok"]:
        lines.append("✅ verify-complete: READY — 全部章节已完成，可生成最终成果物")
    else:
        lines.append("❌ verify-complete: BLOCKED — 以下章节尚未完成，禁止生成最终成果物：")
        for ch in result["pending"]:
            lines.append(f"  - [{ch['id']}] {ch['title']}（{ch['state']}）")
            for r in ch["reasons"]:
                lines.append(f"      · {r}")
        if result["total"] == 0:
            lines.append("  - session 中没有任何章节（init 未正确种子化）")
    return "\n".join(lines)


def record_override(session_path, data, actor, target):
    """把 --force 覆盖动作写进 session 的审查日志留痕。"""
    data.setdefault("overrides", []).append({
        "at": _now(),
        "actor": actor,
        "target": target,
        "note": "verify-complete 未通过，但通过 --force 强制生成成果物",
    })
    try:
        save_session(session_path, data)
    except OSError:
        pass  # 留痕失败不阻塞（如只读 FS）；warning 仍会打印


# ── 子命令实现 ─────────────────────────────────────

def cmd_init(args):
    session_path = Path(args.session) if args.session else default_session_path()

    # chapters 来源：--chapters-file（JSON 数组）或 --chapters（JSON 字符串）
    raw = None
    if args.chapters_file:
        raw = Path(args.chapters_file).read_text(encoding="utf-8")
    elif args.chapters:
        raw = args.chapters
    if not raw:
        print("错误：init 需要 --chapters '<json数组>' 或 --chapters-file <path>", file=sys.stderr)
        return 1
    try:
        items = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"错误：--chapters 不是合法 JSON：{e}", file=sys.stderr)
        return 1
    if not isinstance(items, list) or not items:
        print("错误：--chapters 必须是非空 JSON 数组", file=sys.stderr)
        return 1

    chapters = []
    for i, it in enumerate(items, start=1):
        if isinstance(it, str):
            it = {"title": it}
        title = it.get("title", f"章节{i}")
        cid = it.get("id") or f"chap_{i}"
        draft = it.get("draft_file") or f"drafts/{i}_{title}.md"
        chapters.append({
            "id": cid,
            "order": it.get("order", i),
            "title": title,
            "draft_file": draft,
            "state": "PENDING",
            "history": [{"state": "PENDING", "at": _now()}],
        })

    if session_path.exists() and not args.force:
        print(f"错误：session 已存在：{session_path}（如需重建请加 --force）", file=sys.stderr)
        return 1

    data = {
        "schema_version": SCHEMA_VERSION,
        "solution_name": args.solution or "",
        "plan_file": args.plan or "",
        "created_at": _now(),
        "chapters": chapters,
    }
    save_session(session_path, data)
    print(f"已创建写作 session：{session_path}")
    print(format_report(evaluate_session(data, session_path.resolve().parent.parent.parent)))
    return 0


def _resolve_session(args):
    if args.session:
        p = Path(args.session)
        return p if p.exists() else None
    return find_session()


def _project_root_for(session_path):
    # session 默认在 <root>/docs/specs/writing_session.json -> root 上溯两级
    sp = Path(session_path).resolve()
    if sp.parent.name == "specs" and sp.parent.parent.name == "docs":
        return sp.parent.parent.parent
    return Path.cwd()


def cmd_mark(args):
    session_path = _resolve_session(args)
    if not session_path:
        print("错误：未找到写作 session（先运行 init）", file=sys.stderr)
        return 1
    data = load_session(session_path)

    target_state = CHECKPOINT_TO_STATE.get(args.checkpoint)
    if not target_state:
        print(f"错误：未知检查点 {args.checkpoint}（可用：{', '.join(CHECKPOINT_TO_STATE)}）", file=sys.stderr)
        return 1

    ch = next((c for c in data["chapters"] if c["id"] == args.chapter or c.get("title") == args.chapter), None)
    if not ch:
        ids = ", ".join(c["id"] for c in data["chapters"])
        print(f"错误：session 中无章节 '{args.chapter}'（现有：{ids}）", file=sys.stderr)
        return 1

    cur = ch.get("state", "PENDING")
    cur_idx = STATE_ORDER.index(cur) if cur in STATE_ORDER else -1
    tgt_idx = STATE_ORDER.index(target_state)
    # 只允许推进到"当前的下一级"或重复当前级；跳级需 --force
    if not args.force and tgt_idx > cur_idx + 1:
        expected = STATE_ORDER[cur_idx + 1]
        print(f"错误：{ch['id']} 当前 {cur}，不可跳到 {target_state}（应先 {expected}）。"
              f"审查顺序不可颠倒；确需跳级加 --force", file=sys.stderr)
        return 2
    if not args.force and tgt_idx < cur_idx:
        print(f"错误：{ch['id']} 当前 {cur}，不可回退到 {target_state}（如需加 --force）", file=sys.stderr)
        return 2

    ch["state"] = target_state
    ch.setdefault("history", []).append({
        "state": target_state, "at": _now(), "note": args.note or ""
    })
    save_session(session_path, data)
    print(f"[{ch['id']}] {ch['title']} -> {target_state}")
    return 0


def cmd_status(args):
    session_path = _resolve_session(args)
    if not session_path:
        print("错误：未找到写作 session（先运行 init）", file=sys.stderr)
        return 1
    data = load_session(session_path)
    root = _project_root_for(session_path)
    result = evaluate_session(data, root)
    print(f"session：{session_path}")
    print(format_report(result))
    return 0


def cmd_verify_complete(args):
    session_path = _resolve_session(args)
    if not session_path:
        print("❌ verify-complete: BLOCKED — 未找到写作 session（先运行 init 种子化章节）", file=sys.stderr)
        return 2
    data = load_session(session_path)
    root = _project_root_for(session_path)
    result = evaluate_session(data, root)
    print(format_report(result))
    return 0 if result["ok"] else 2


def cmd_assemble(args):
    session_path = _resolve_session(args)
    if not session_path:
        print("❌ assemble: BLOCKED — 未找到写作 session（先运行 init）", file=sys.stderr)
        return 2
    data = load_session(session_path)
    root = _project_root_for(session_path)
    result = evaluate_session(data, root)

    if not result["ok"]:
        if not args.force:
            print(format_report(result), file=sys.stderr)
            print("\n拒绝组装：仍有章节未完成。修复后重试，或（确认无误时）加 --force 覆盖。", file=sys.stderr)
            return 2
        record_override(session_path, data, actor="writing_session.py assemble", target=str(args.output))
        print("⚠️  --force：verify-complete 未通过仍强制组装（已写入 session 覆盖留痕）", file=sys.stderr)

    # 按 order 排序拼接草稿，重写图片路径 ../output/images/ -> output/images/
    chapters = sorted(data["chapters"], key=lambda c: c.get("order", 0))
    parts = []
    for ch in chapters:
        draft_abs = root / ch["draft_file"]
        if not draft_abs.exists():
            if not args.force:
                print(f"错误：草稿缺失 {ch['draft_file']}", file=sys.stderr)
                return 2
            continue
        text = draft_abs.read_text(encoding="utf-8")
        text = text.replace("](../output/images/", "](output/images/")
        parts.append(text.rstrip())

    assembled = "\n\n".join(parts) + "\n"
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(assembled, encoding="utf-8")
    print(f"已组装最终方案：{out_path}（{len(chapters)} 章）")
    return 0


# ── CLI ────────────────────────────────────────────

def build_parser():
    p = argparse.ArgumentParser(description="Solution Master 写作 session 状态机 + 完成门禁")
    sub = p.add_subparsers(dest="cmd", required=True)

    pi = sub.add_parser("init", help="从计划种子化 session")
    pi.add_argument("--solution", help="方案名称")
    pi.add_argument("--plan", help="计划文件路径（记录用）")
    pi.add_argument("--chapters", help="章节 JSON 数组，如 '[{\"title\":\"背景\"},...]'")
    pi.add_argument("--chapters-file", help="章节 JSON 数组文件路径")
    pi.add_argument("--session", help="session 文件路径（默认 docs/specs/writing_session.json）")
    pi.add_argument("--force", action="store_true", help="覆盖已存在的 session")
    pi.set_defaults(func=cmd_init)

    pm = sub.add_parser("mark", help="记录某章状态推进")
    pm.add_argument("chapter", help="章节 id 或标题")
    pm.add_argument("checkpoint", choices=list(CHECKPOINT_TO_STATE.keys()),
                    help="drafted / spec-pass / quality-pass")
    pm.add_argument("--note", help="备注")
    pm.add_argument("--session", help="session 文件路径")
    pm.add_argument("--force", action="store_true", help="允许跳级/回退（默认禁止）")
    pm.set_defaults(func=cmd_mark)

    ps = sub.add_parser("status", help="打印进度表")
    ps.add_argument("--session", help="session 文件路径")
    ps.set_defaults(func=cmd_status)

    pv = sub.add_parser("verify-complete", help="全部完成退出 0，否则退出 2")
    pv.add_argument("--session", help="session 文件路径")
    pv.set_defaults(func=cmd_verify_complete)

    pa = sub.add_parser("assemble", help="verify-complete 后拼接草稿为最终 Markdown")
    pa.add_argument("--output", required=True, help="输出 Markdown 路径，如 output/方案名.md")
    pa.add_argument("--session", help="session 文件路径")
    pa.add_argument("--force", action="store_true", help="未完成仍强制组装（写入覆盖留痕）")
    pa.set_defaults(func=cmd_assemble)

    return p


def main():
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
