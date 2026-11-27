#!/usr/bin/env python3
"""AI 漫剧生成器核心脚本"""

import os
import sys
import json
import time
import base64
import argparse
import urllib.request
from typing import List, Dict

# 风格提示词映射
STYLE_PROMPTS = {
    "japanese_healing": "日式治愈系动漫风格，温暖柔和的色彩，日常感，治愈氛围",
    "ghibli": "吉卜力动画风格，宫崎骏画风，梦幻童话，细腻的手绘质感，温暖的光影",
    "chinese_ink": "国风水墨风格，传统中国水墨画，淡墨渲染，意境悠远，留白艺术",
    "american_cartoon": "美式卡通风格，迪士尼皮克斯风格，色彩鲜艳，角色生动，3D质感",
    "pencil_sketch": "铅笔素描风格，黑白手绘，线条细腻，素描质感，艺术感",
    "watercolor": "水彩画风格，水彩晕染效果，柔和透明，艺术插画感",
    "chibi_cute": "Q版萌系风格，可爱卡通，大头小身，萌系表情，治愈可爱",
    "anime_2d": "日式动漫2D风格，二次元，动漫画风，精致细腻，动漫美学",
}

def image_to_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.standard_b64encode(f.read()).decode("utf-8")

def get_mime_type(image_path: str) -> str:
    ext = os.path.splitext(image_path)[1].lower()
    mime_map = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
        ".bmp": "image/bmp",
    }
    return mime_map.get(ext, "image/jpeg")

def generate_script(client, theme: str, scenes: int) -> List[Dict]:
    """使用大模型生成剧本"""
    from volcenginesdkarkruntime import Ark

    prompt = f"""请为以下主题生成一个{scenes}个场景的漫剧剧本：

主题：{theme}

要求：
1. 每个场景包含：场景标题、镜头描述、动作描述、时长（秒）
2. 场景之间要有连贯性，形成完整的故事线
3. 镜头描述要具体（远景/中景/特写等）
4. 动作描述要详细，便于生成视频
5. 每个场景时长建议5-8秒

请按以下格式输出：

【场景1】场景标题
镜头：镜头描述
动作：动作描述
时长：X秒

【场景2】场景标题
镜头：镜头描述
动作：动作描述
时长：X秒

...以此类推"""

    response = client.chat.completions.create(
        model="doubao-seed-2.0-code",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )

    script_text = response.choices[0].message.content
    return parse_script(script_text)

def parse_script(script_text: str) -> List[Dict]:
    """解析剧本文本为结构化数据"""
    scenes = []
    current_scene = {}

    for line in script_text.strip().split("\n"):
        line = line.strip()
        if not line:
            continue

        if line.startswith("【场景") and "】" in line:
            if current_scene:
                scenes.append(current_scene)
            current_scene = {"title": line.split("】")[1].strip() if "】" in line else line}
        elif line.startswith("镜头："):
            current_scene["shot"] = line.replace("镜头：", "").strip()
        elif line.startswith("动作："):
            current_scene["action"] = line.replace("动作：", "").strip()
        elif line.startswith("时长："):
            duration_str = line.replace("时长：", "").strip()
            try:
                current_scene["duration"] = int(duration_str.replace("秒", "").strip())
            except:
                current_scene["duration"] = 5

    if current_scene:
        scenes.append(current_scene)

    return scenes

def generate_scene_video(client, character_image: str, scene: Dict, style: str, ratio: str, output_path: str):
    """为单个场景生成视频"""
    style_prompt = STYLE_PROMPTS.get(style, STYLE_PROMPTS["anime_2d"])

    # 构建提示词
    action = scene.get("action", "")
    shot = scene.get("shot", "")
    prompt_text = f"{style_prompt}。{shot}，{action}，高画质，动漫风格"

    image_b64 = image_to_base64(character_image)
    mime_type = get_mime_type(character_image)
    duration = scene.get("duration", 5)
    if duration not in [5, 10]:
        duration = 5

    content = [
        {
            "type": "image_url",
            "image_url": {
                "url": f"data:{mime_type};base64,{image_b64}"
            }
        },
        {"type": "text", "text": prompt_text}
    ]

    print(f"    生成场景: {scene.get('title', 'Unknown')}")
    print(f"    提示词: {prompt_text}")

    create_result = client.content_generation.tasks.create(
        model="doubao-seedance-1-5-pro-251215",
        content=content,
        ratio=ratio,
        duration=duration,
        watermark=False,
    )

    task_id = create_result.id

    # 轮询等待完成
    poll_interval = 10
    max_wait = 600
    elapsed = 0

    while elapsed < max_wait:
        time.sleep(poll_interval)
        elapsed += poll_interval
        get_result = client.content_generation.tasks.get(task_id=task_id)
        status = get_result.status

        if status == "succeeded":
            video_url = None
            if hasattr(get_result, "content") and get_result.content:
                for item in get_result.content:
                    if hasattr(item, "video_url"):
                        video_url = item.video_url
                        break
                    elif hasattr(item, "url"):
                        video_url = item.url
                        break

            if video_url:
                os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
                urllib.request.urlretrieve(video_url, output_path)
                return True
            return False

        elif status == "failed":
            error_msg = getattr(get_result, "error", "未知错误")
            print(f"    场景生成失败: {error_msg}")
            return False

    print(f"    场景生成超时")
    return False

def main():
    parser = argparse.ArgumentParser(description="Manga Drama Generator")
    parser.add_argument("--character", required=True, help="主角图片路径")
    parser.add_argument("--theme", default="", help="漫剧主题/情节")
    parser.add_argument("--script-file", default="", help="剧本文件路径（可选）")
    parser.add_argument("--scenes", type=int, default=4, help="分镜数量")
    parser.add_argument("--style", default="anime_2d", choices=list(STYLE_PROMPTS.keys()), help="漫画风格")
    parser.add_argument("--ratio", default="16:9", choices=["16:9", "9:16", "1:1"], help="视频比例")
    parser.add_argument("--duration", type=int, default=5, help="每个分镜时长")
    parser.add_argument("--output-dir", required=True, help="输出目录")
    args = parser.parse_args()

    if not os.path.exists(args.character):
        print(f"错误：角色图片不存在: {args.character}", file=sys.stderr)
        sys.exit(1)

    api_key = os.environ.get("ARK_API_KEY")
    if not api_key:
        print("错误：请设置环境变量 ARK_API_KEY", file=sys.stderr)
        sys.exit(1)

    try:
        from volcenginesdkarkruntime import Ark
    except ImportError:
        print("错误：请先安装 SDK: pip install 'volcengine-python-sdk[ark]'", file=sys.stderr)
        sys.exit(1)

    client = Ark(
        base_url="https://ark.cn-beijing.volces.com/api/v3",
        api_key=api_key,
    )

    os.makedirs(args.output_dir, exist_ok=True)

    # 获取剧本
    if args.script_file and os.path.exists(args.script_file):
        print(f"[manga-drama] 读取剧本文件: {args.script_file}")
        with open(args.script_file, "r", encoding="utf-8") as f:
            script_text = f.read()
        scenes = parse_script(script_text)
    elif args.theme:
        print(f"[manga-drama] 正在为主题生成剧本: {args.theme}")
        scenes = generate_script(client, args.theme, args.scenes)
    else:
        print("错误：请提供 --theme 或 --script-file", file=sys.stderr)
        sys.exit(1)

    if not scenes:
        print("错误：未能解析剧本", file=sys.stderr)
        sys.exit(1)

    print(f"[manga-drama] 剧本生成完成，共 {len(scenes)} 个场景")
    for i, scene in enumerate(scenes, 1):
        print(f"  场景{i}: {scene.get('title', 'Unknown')}")

    # 保存剧本
    script_path = os.path.join(args.output_dir, "script.txt")
    with open(script_path, "w", encoding="utf-8") as f:
        for i, scene in enumerate(scenes, 1):
            f.write(f"【场景{i}】{scene.get('title', '')}\n")
            f.write(f"镜头：{scene.get('shot', '')}\n")
            f.write(f"动作：{scene.get('action', '')}\n")
            f.write(f"时长：{scene.get('duration', 5)}秒\n\n")
    print(f"[manga-drama] 剧本已保存: {script_path}")

    # 生成每个场景的视频
    print(f"[manga-drama] 开始生成视频...")
    video_files = []

    for i, scene in enumerate(scenes, 1):
        print(f"\n  正在生成场景 {i}/{len(scenes)}...")
        output_path = os.path.join(args.output_dir, f"scene_{i}.mp4")

        success = generate_scene_video(
            client=client,
            character_image=args.character,
            scene=scene,
            style=args.style,
            ratio=args.ratio,
            output_path=output_path
        )

        if success:
            file_size = os.path.getsize(output_path)
            print(f"  场景 {i} 生成成功: {output_path} ({file_size/1024/1024:.1f} MB)")
            video_files.append(output_path)
        else:
            print(f"  场景 {i} 生成失败")

    # 保存元数据
    drama_info = {
        "theme": args.theme,
        "style": args.style,
        "ratio": args.ratio,
        "total_scenes": len(scenes),
        "generated_scenes": len(video_files),
        "video_files": video_files,
        "output_dir": args.output_dir,
    }
    info_path = os.path.join(args.output_dir, "drama_info.json")
    with open(info_path, "w", encoding="utf-8") as f:
        json.dump(drama_info, f, ensure_ascii=False, indent=2)

    print(f"\n[manga-drama] 漫剧生成完成!")
    print(f"  输出目录: {args.output_dir}")
    print(f"  成功生成: {len(video_files)}/{len(scenes)} 个场景")
    print(f"  视频文件:")
    for vf in video_files:
        print(f"    - {vf}")


if __name__ == "__main__":
    main()
