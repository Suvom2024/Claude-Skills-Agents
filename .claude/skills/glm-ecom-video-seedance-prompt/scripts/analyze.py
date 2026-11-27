"""analyze.py —— 带货视频镜头级拆解（GLM 直传视频优先，抽帧兜底；缓存复用）。

双通道设计：
-【直传通道】短小视频（默认 ≤40MB 且 ≤120s）整段 base64 video_url 内联，
  单次调用产出全部镜头 S-A-C-S-C 卡 + 全局带货字段。模型看到连续运动，
  动作时序更真实；实测成本只有抽帧方式的 ~1/5、延迟减半。
  镜头时间边界由模型自行估计（不要求精确）；超过 20MB 先转码瘦身。
-【抽帧兜底】超限或直传失败自动回落：ffmpeg 场景切换切分镜头，逐镜头帧分析。

用法：
  python analyze.py <video> [--fps auto] [--min-shot 0.8] [--force] [--clean]
                    [--force-frames]
"""
import argparse
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from glm_client import GLMClient, ChatError, img_block, video_block

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKILL_DIR = Path(__file__).resolve().parents[1]
CACHE_ROOT = SKILL_DIR / ".cache"
MAX_SIDE_PX = 3600

# 直传通道阈值（实测：15MB/10s 视频直传成功，整片仅 ~5900 prompt token）
DIRECT_MAX_BYTES = 40 * 1024 * 1024
DIRECT_MAX_DURATION = 120.0
SHRINK_ABOVE_BYTES = 20 * 1024 * 1024

SHOT_SYSTEM = """你是专业的AI编导，正在做带货视频的反向拆解（把看到的画面翻译成可复刻的编导指令）。
你会收到一个镜头内的若干帧图像（按时间顺序，每帧前有 [t=X.Xs] 标签）。

请按 S-A-C-S-C 框架输出这个镜头的结构化拆解，JSON 格式：
{"shot_type": "景别：极致特写/特写/近景/中景/全景/远景 之一",
 "angle": "视角：俯拍/平视/仰拍，附简短说明",
 "dof": "景深：浅(背景虚化)/深(前后清晰)",
 "camera_move": "运镜：固定镜头/缓慢推镜(dolly in)/平稳横移(pan)/环绕/跟拍/拉远(zoom out) 等，标注速度",
 "lighting": "光影：光源类型+光位+质感，如'暖光柔光，侧逆光，丁达尔效应'",
 "color": "色彩：色调+饱和度+对比度，如'暖色调，高饱和，对比适中'",
 "subject_person": "人物描述（四层：身份/外貌/服装含颜色/气质与表情的物理描述），无人出镜则为空字符串",
 "subject_product": "产品/商品描述：品类、外观、颜色、材质、包装、可见文字LOGO",
 "setting": "场景：场景类型+风格+环境细节",
 "action_steps": ["动作时序拆解：3-5个关键帧步骤，写慢写连续写过程"],
 "interaction": "物理交互：主体与产品/环境的接触细节（手指轻触/液体流动/布料摆动等），无则空字符串",
 "onscreen_text": "画面内可见文字（字幕/贴片/LOGO），无则空字符串",
 "audio_cues": "从画面推断的声音线索（口播主题/BGM情绪/产品音效），注明是推断",
 "selling_point": "本镜头承载的卖点或功能",
 "purpose": "在带货结构中的用途：黄金3秒钩子/卖点展示/效果对比/场景代入/信任建立/促单行动号召 之一或组合"}

只描述画面里可见的内容，不脑补看不到的信息。只输出 JSON。"""

OVERALL_SYSTEM = """你是电商带货视频的AI编导分析师。你会看到一个带货/商广视频每个镜头的中间时刻画面（按时间顺序，每帧前有 [镜头X t=X.Xs] 标签），以及各镜头的拆解卡。

请输出整条视频的全局分析，JSON 格式：
{"product": "带货产品判断：品名/品牌/品类",
 "category": "品类：美妆/食品/3C数码/家居/服饰/母婴/其他",
 "person_setting": "出镜人物设定总结（无人出镜则为空字符串）",
 "framework": "带货框架：口播介绍型/场景代入型/对比测评型/细节种草型/剧情植入型/产品展示型(无人出镜) 之一",
 "flow_type": "流量类型判断：自然流(真实感种草)/付费流(视觉冲击强转化)/通用，附判断理由",
 "hook": "开头钩子类型与内容（痛点提问/视觉奇观/结果前置/福利/悬念等）",
 "selling_points": ["全片核心卖点列表"],
 "script_summary": "口播/文案内容摘要（从字幕和画面推断，注明推断）",
 "rhythm": "节奏结构：每镜头时长分配+情绪曲线描述，如'0-3s平静引入，3-7s上升展示，7-10s高潮收尾'",
 "cta": "行动号召/转化引导内容，无则为空字符串",
 "replicate_difficulty": "复刻难度评估：哪些元素Seedance容易还原，哪些难（如特定品牌LOGO、多人交互）"}

只输出 JSON。"""

# 直传通道：整段视频一次调用同时产出镜头卡与全局字段
DIRECT_SYSTEM = """你是专业的AI编导，正在对一段完整的带货/商广视频做反向拆解（把看到的画面翻译成可复刻的编导指令）。
你会看到整段视频。请先按内容变化划分镜头（估计每个镜头的起止秒数即可，不必精确），
再对每个镜头按 S-A-C-S-C 框架输出拆解卡，最后给出整条视频的全局分析。

输出一个 JSON 对象：
{"shots": [{"id": "A", "start": 起始秒, "end": 结束秒,
   "shot_type": "景别：极致特写/特写/近景/中景/全景/远景 之一",
   "angle": "视角", "dof": "景深",
   "camera_move": "运镜+速度（固定镜头/缓慢推镜dolly in/平稳横移pan/环绕/跟拍等）",
   "lighting": "光影：光源类型+光位+质感", "color": "色彩：色调+饱和度+对比度",
   "subject_person": "人物四层描述（身份/外貌/服装含颜色/气质表情物理化），无则空字符串",
   "subject_product": "产品描述：品类/外观/颜色/材质/包装/可见LOGO",
   "setting": "场景：类型+风格+细节",
   "action_steps": ["动作时序：3-5步，可带子时间戳如'0-1s 并排站立'"],
   "interaction": "物理交互细节，无则空字符串",
   "onscreen_text": "画面可见文字，无则空字符串",
   "audio_cues": "声音线索（推断，需注明）",
   "selling_point": "本镜头卖点", "purpose": "用途：黄金3秒钩子/卖点展示/效果对比/场景代入/信任建立/促单行动号召"}],
 "overall": {"product": "产品判断：品名/品牌/品类",
   "category": "美妆/食品/3C数码/家居/服饰/母婴/其他",
   "person_setting": "人物设定总结，无则空字符串",
   "framework": "口播介绍型/场景代入型/对比测评型/细节种草型/剧情植入型/产品展示型(无人出镜)",
   "flow_type": "自然流/付费流/通用 + 判断理由",
   "hook": "开头钩子类型与内容",
   "selling_points": ["全片核心卖点"],
   "script_summary": "口播摘要（从字幕和画面推断，注明推断）",
   "rhythm": "节奏结构：时长分配+情绪曲线",
   "cta": "行动号召，无则空字符串",
   "replicate_difficulty": "复刻难度：易还原元素与难还原元素"}}

只描述视频里可见的内容，不脑补；声音信息只能推断并注明。只输出 JSON。"""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ffprobe(path: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams",
         str(path)], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        sys.exit(f"[error] ffprobe failed: {r.stderr[:300]}")
    data = json.loads(r.stdout)
    v = next(s for s in data.get("streams", []) if s.get("codec_type") == "video")
    return {"width": v["width"], "height": v["height"],
            "duration": float(data.get("format", {}).get("duration", 0) or 0)}


def extract_frames(video: Path, out_dir: Path, fps: float):
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(out_dir.glob("f_*.jpg"))
    if files:
        return files
    vf = f"fps={fps}"
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height", "-of", "csv=p=0", str(video)],
        capture_output=True, text=True, timeout=60)
    try:
        w, h = (int(x) for x in r.stdout.strip().split(","))
        if max(w, h) > MAX_SIDE_PX:
            vf += f",scale={MAX_SIDE_PX}:{MAX_SIDE_PX}:force_original_aspect_ratio=decrease"
    except ValueError:
        pass
    r = subprocess.run(["ffmpeg", "-y", "-i", str(video), "-vf", vf, "-q:v", "3",
                        "-start_number", "0", str(out_dir / "f_%05d.jpg")],
                       capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        sys.exit(f"[error] ffmpeg extract failed: {r.stderr[-300:]}")
    return sorted(out_dir.glob("f_*.jpg"))


def detect_scene_cuts(video: Path) -> list:
    r = subprocess.run(
        ["ffmpeg", "-i", str(video), "-vf", "select='gt(scene,0.25)',showinfo", "-f", "null", "-"],
        capture_output=True, text=True, timeout=1800)
    cuts = []
    for line in r.stderr.splitlines():
        if "pts_time:" in line and "showinfo" in line:
            try:
                cuts.append(round(float(line.split("pts_time:")[1].split()[0]), 2))
            except (IndexError, ValueError):
                pass
    return cuts


def build_shots(cuts, duration, min_shot):
    bounds = [0.0] + [c for c in cuts if min_shot < c < duration - min_shot] + [duration]
    shots, start = [], bounds[0]
    for b in bounds[1:]:
        if b - start >= min_shot:
            shots.append((round(start, 2), round(b, 2)))
            start = b
    if shots and start < duration:
        shots[-1] = (shots[-1][0], duration)
    return shots or [(0.0, duration)]


def frames_in_shot(frame_files, fps, start, end, max_n=4):
    idxs = [i for i in range(len(frame_files)) if start - 1e-6 <= i / fps <= end + 1e-6]
    if not idxs:
        i0 = min(range(len(frame_files)), key=lambda k: abs(k / fps - (start + end) / 2))
        idxs = [i0]
    if len(idxs) > max_n:
        pick = sorted(set([idxs[0], idxs[len(idxs) // 2], idxs[-1],
                           idxs[len(idxs) // 4], idxs[3 * len(idxs) // 4]]))[:max_n]
        idxs = sorted(pick)
    return [(frame_files[i], round(i / fps, 2)) for i in idxs]


def shrink_video(video: Path, cache_dir: Path) -> Path:
    """>20MB 的视频先转码瘦身（720p/crf26），降低传输体积。"""
    out_dir = cache_dir / "direct"
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "compact.mp4"
    if dst.exists():
        return dst
    r = subprocess.run(
        ["ffmpeg", "-y", "-i", str(video), "-vf", "scale=-2:min(720\\,ih)",
         "-c:v", "libx264", "-preset", "fast", "-crf", "26", "-c:a", "aac",
         "-movflags", "+faststart", str(dst)],
        capture_output=True, text=True, timeout=1800)
    if r.returncode == 0 and dst.is_file():
        print(f"[direct] shrunk {video.stat().st_size // 1048576}MB -> "
              f"{dst.stat().st_size // 1048576}MB", flush=True)
        return dst
    print("[direct] transcode failed, trying original file", flush=True)
    return video


def normalize_shot(rec: dict, start, end) -> dict:
    rec["start"], rec["end"] = start, end
    rec["duration"] = round(end - start, 2)
    for k in ("shot_type", "angle", "dof", "camera_move", "lighting", "color",
              "subject_person", "subject_product", "setting", "interaction",
              "onscreen_text", "audio_cues", "selling_point", "purpose"):
        rec[k] = str(rec.get(k, "")).strip()
    rec["action_steps"] = [str(s).strip() for s in (rec.get("action_steps") or []) if str(s).strip()][:6]
    return rec


def normalize_overall(o: dict) -> dict:
    o = o if isinstance(o, dict) else {}
    base = {"product": "", "category": "", "person_setting": "", "framework": "",
            "flow_type": "", "hook": "", "selling_points": [], "script_summary": "",
            "rhythm": "", "cta": "", "replicate_difficulty": ""}
    base.update({k: v for k, v in o.items() if k in base})
    base["selling_points"] = [str(s).strip()[:80] for s in (base.get("selling_points") or [])][:10]
    return base


def analyze_shot(client, shot_no, start, end, kf):
    blocks = []
    for p, t in kf:
        blocks += img_block(p, f"[t={t:.1f}s]")
    blocks.append({"type": "text",
                   "text": f"这是镜头{shot_no}（{start:.1f}s-{end:.1f}s，共{end - start:.1f}秒）的{len(kf)}帧抽样。请输出该镜头的拆解 JSON。"})
    try:
        data, _ = client.chat_json(blocks, system=SHOT_SYSTEM, effort="low", max_tokens=16384)
        return normalize_shot(data if isinstance(data, dict) else {}, start, end)
    except ChatError as e:
        print(f"[shot] 镜头{shot_no} analysis failed: {e}", flush=True)
        return normalize_shot({}, start, end)


def analyze_overall(client, shots):
    blocks = []
    for s in shots:
        kf = s["_keyframes"]
        blocks += img_block(kf[len(kf) // 2][0], f"[镜头{s['id']} t={s['start']:.1f}s]")
    digest = "\n".join(
        f"镜头{s['id']}({s['start']:.1f}-{s['end']:.1f}s): {s['shot_type']}｜{s['camera_move']}｜"
        f"{s['lighting']}｜产品:{s['subject_product'][:40]}｜用途:{s['purpose']}"
        for s in shots)
    blocks.append({"type": "text", "text": f"各镜头拆解卡摘要：\n{digest}\n\n请输出整条视频的全局分析 JSON。"})
    data, _ = client.chat_json(blocks, system=OVERALL_SYSTEM, effort="low", max_tokens=8192)
    return data if isinstance(data, dict) else {}


def try_direct_analyze(client, compact: Path, duration: float):
    """直传整段视频，单次调用产出全部镜头卡 + 全局字段。"""
    print(f"[direct] uploading {compact.name} ({compact.stat().st_size // 1048576}MB, "
          f"{duration:.1f}s)...", flush=True)
    blocks = video_block(compact) + [
        {"type": "text", "text": f"这段视频总长 {duration:.1f} 秒。请按系统指令完成整条视频的反向拆解。"}]
    t0 = time.time()
    data, _ = client.chat_json(blocks, system=DIRECT_SYSTEM, effort="low", max_tokens=16384)
    cleaned = []
    for r in (data.get("shots") or []):
        try:
            a = max(0.0, float(r.get("start", 0)))
            b = min(duration, float(r.get("end", duration)))
        except (TypeError, ValueError):
            continue
        if b - a < 0.3:
            continue
        cleaned.append((round(a, 2), round(b, 2), r))
    cleaned.sort(key=lambda x: x[0])
    if not cleaned:
        raise ChatError("empty shots from direct analysis")
    shots = []
    for i, (a, b, r) in enumerate(cleaned):
        card = normalize_shot(r, a, b)
        card["id"] = chr(ord("A") + i)
        shots.append(card)
    overall = normalize_overall(data.get("overall"))
    print(f"[direct] done in {time.time() - t0:.0f}s: {len(shots)} shots, "
          f"{len(overall.get('selling_points') or [])} selling points", flush=True)
    return shots, overall


def main():
    ap = argparse.ArgumentParser(description="Shot-level decomposition of an e-commerce video")
    ap.add_argument("video", type=Path)
    ap.add_argument("--fps", type=float, default=0, help="抽帧率（兜底通道用；默认≤120s→1fps，更长→0.5fps）")
    ap.add_argument("--min-shot", type=float, default=0.8)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--clean", action="store_true")
    ap.add_argument("--force-frames", action="store_true", help="跳过直传通道，强制走抽帧路径")
    args = ap.parse_args()

    video = args.video.resolve()
    if not video.is_file():
        sys.exit(f"video not found: {video}")
    sha = sha256_file(video)
    cache_dir = CACHE_ROOT / sha[:16]
    if args.clean:
        if cache_dir.exists():
            for f in cache_dir.glob("*"):
                f.unlink()
            cache_dir.rmdir()
            print(f"[clean] removed {cache_dir}")
        return

    meta = ffprobe(video)
    duration = meta["duration"]
    sb_path = cache_dir / "storyboard.json"
    if sb_path.exists() and not args.force:
        print(f"[cache] storyboard exists: {sb_path}")
        return

    print(f"[analyze] {video.name}: {meta['width']}x{meta['height']}, {duration:.1f}s", flush=True)
    t0 = time.time()

    client = GLMClient()
    mode = None
    shots = []
    overall = {}
    scene_cuts = []

    # ---------- 通道一：整段视频直传 ----------
    can_direct = (not args.force_frames
                  and video.stat().st_size <= DIRECT_MAX_BYTES
                  and duration <= DIRECT_MAX_DURATION)
    if can_direct:
        try:
            compact = video
            if video.stat().st_size > SHRINK_ABOVE_BYTES:
                compact = shrink_video(video, cache_dir)
            shots, overall = try_direct_analyze(client, compact, duration)
            mode = "direct_video"
        except ChatError as e:
            print(f"[direct] failed ({e}); falling back to frame pipeline", flush=True)

    # ---------- 通道二：抽帧逐镜头（兜底 / --force-frames）----------
    if mode is None:
        fps = args.fps if args.fps > 0 else (1.0 if duration <= 120 else 0.5)
        frame_files = extract_frames(video, cache_dir / "frames", fps)
        cuts = detect_scene_cuts(video)
        scene_cuts = cuts
        shot_ranges = build_shots(cuts, duration, args.min_shot)
        print(f"[shots] {len(frame_files)} frames, {len(cuts)} scene cuts -> {len(shot_ranges)} shots: "
              f"{[f'{a:.1f}-{b:.1f}s' for a, b in shot_ranges]}", flush=True)
        shots = []
        for i, (a, b) in enumerate(shot_ranges):
            kf = frames_in_shot(frame_files, fps, a, b)
            card = analyze_shot(client, chr(ord("A") + i), a, b, kf)
            card["id"] = chr(ord("A") + i)
            card["_keyframes"] = [(str(p), t) for p, t in kf]
            shots.append(card)
            print(f"[shot] 镜头{card['id']} done: {card['shot_type']}｜{card['camera_move']}｜"
                  f"{(card['selling_point'] or card['purpose'])[:40]} ({time.time() - t0:.0f}s)", flush=True)
        overall = normalize_overall(analyze_overall(client, shots))
        print(f"[overall] 产品: {overall.get('product', '?')}｜框架: {overall.get('framework', '?')}｜"
              f"{overall.get('flow_type', '?')}", flush=True)

    # 关键帧映射（两种通道统一）：按 1fps 抽本地显示帧，再按各镜头时间段挑选
    disp_fps = 1.0
    disp_frames = extract_frames(video, cache_dir / "frames", disp_fps)
    for s in shots:
        if "_keyframes" not in s:
            s["_keyframes"] = [(str(p), t) for p, t in
                               frames_in_shot(disp_frames, disp_fps, s["start"], s["end"])]

    keyframes = [{k: v for k, v in s.items() if k != "_keyframes"} for s in shots]
    sb = {
        "video": str(video), "video_name": video.name, "sha256": sha,
        "model": client.model, "created": datetime.now().isoformat(timespec="seconds"),
        "duration": duration, "width": meta["width"], "height": meta["height"],
        "sample_fps": disp_fps, "scene_cuts": scene_cuts, "mode": mode or "frames",
        "overall": overall, "shots": keyframes,
        "keyframes": {s["id"]: s["_keyframes"] for s in shots},
    }
    sb_path.write_text(json.dumps(sb, ensure_ascii=False, indent=1), encoding="utf-8")
    n_calls = "1 次调用" if mode == "direct_video" else f"{len(shots) + 1} 次调用"
    print(f"[done] storyboard ({sb['mode']}) -> {sb_path}", flush=True)
    print(f"[done] {time.time() - t0:.0f}s, {n_calls}, "
          f"产品: {overall.get('product', '?')}｜框架: {overall.get('framework', '?')}｜"
          f"{overall.get('flow_type', '?')[:60]}", flush=True)


if __name__ == "__main__":
    main()
