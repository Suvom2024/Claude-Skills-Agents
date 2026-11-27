#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
展览展厅规划出图脚本 (Exhibition Layout Planner renderer)

读取规划数据 JSON，渲染成四张独立 HTML 图 + 一个汇总索引页：
  01_分区规划平面图.html   色块分区 + 区域编号名称，叠在原图底图上
  02_参观动线图.html        主/次/疏散动线箭头流线
  03_情绪节奏曲线.html       体验情绪起伏曲线
  04_图例与区域说明.html     色块图例 + 各区展项点位说明
  index.html                汇总索引页

用法:
  python3 scripts/build_plan.py --data plan.json --out /mnt/user-data/outputs/
  python3 scripts/build_plan.py --data plan.json --out OUT --only 1,2

JSON 结构见 references/render-spec.md
"""
import argparse, base64, json, mimetypes, os, sys, html

# ---------- 通用工具 ----------

def load_data(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def img_to_data_uri(path):
    if not path or not os.path.exists(path):
        return None
    mime, _ = mimetypes.guess_type(path)
    if not mime:
        mime = "image/jpeg"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"

def esc(s):
    return html.escape(str(s)) if s is not None else ""

def pts_to_str(points):
    return " ".join(f"{p[0]},{p[1]}" for p in points)

# ---------- 共享样式与页面框架 ----------

BASE_CSS = """
:root{
  --ink:#2b2b2b; --sub:#7a7a7a; --line:#1f3a5f; --paper:#f7f6f2;
  --primary:#D7263D; --secondary:#5B8DEF; --evac:#2E7D32;
}
*{box-sizing:border-box;margin:0;padding:0;}
body{font-family:"PingFang SC","Microsoft YaHei","Hiragino Sans GB","Helvetica Neue",Arial,sans-serif;
     background:var(--paper);color:var(--ink);padding:28px;line-height:1.5;
     -webkit-font-smoothing:antialiased;}
.sheet{max-width:1180px;margin:0 auto;background:#fff;border:1px solid #e6e4dd;
       box-shadow:0 8px 40px rgba(0,0,0,.06);padding:30px 34px 36px;}
.titleblock{display:flex;align-items:flex-start;gap:14px;margin-bottom:6px;}
.corner{position:relative;padding:6px 4px 6px 0;}
.corner:before{content:"";position:absolute;left:0;top:0;width:40px;height:2px;background:var(--line);}
.corner:after{content:"";position:absolute;left:0;top:0;width:2px;height:40px;background:var(--line);}
.zh-title{font-size:30px;font-weight:800;letter-spacing:6px;color:var(--line);padding-left:14px;line-height:1.1;}
.en-title{font-size:11px;letter-spacing:3px;color:var(--sub);padding-left:15px;text-transform:uppercase;margin-top:3px;}
.sheet-tag{margin-left:auto;text-align:right;}
.sheet-tag .big{font-size:13px;font-weight:700;color:var(--line);letter-spacing:2px;}
.sheet-tag .small{font-size:10px;color:var(--sub);letter-spacing:2px;}
.divider{height:2px;background:linear-gradient(90deg,var(--line),transparent);margin:14px 0 18px;}
.note{font-size:12.5px;color:var(--sub);margin-top:18px;border-top:1px dashed #ddd;padding-top:12px;}
.note b{color:var(--ink);}
.legendbar{display:flex;flex-wrap:wrap;gap:14px 22px;margin-top:16px;padding:14px 16px;
           background:#fafafa;border:1px solid #eee;border-radius:6px;}
.legend-item{display:flex;align-items:center;gap:8px;font-size:13px;}
.swatch{width:20px;height:14px;border-radius:3px;border:1px solid rgba(0,0,0,.15);flex:none;}
.lineswatch{width:30px;height:0;flex:none;}
svg{display:block;width:100%;height:auto;}
.stage{border:1px solid #ececec;border-radius:6px;overflow:hidden;background:#fcfcfb;}
"""

def page(title_zh, title_en, sheet_tag_big, sheet_tag_small, body_html, extra_css=""):
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title_zh)}</title>
<style>{BASE_CSS}{extra_css}</style></head>
<body><div class="sheet">
  <div class="titleblock">
    <div class="corner"><div class="zh-title">{esc(title_zh)}</div>
      <div class="en-title">{esc(title_en)}</div></div>
    <div class="sheet-tag"><div class="big">{esc(sheet_tag_big)}</div>
      <div class="small">{esc(sheet_tag_small)}</div></div>
  </div>
  <div class="divider"></div>
  {body_html}
</div></body></html>"""

# ---------- 图 1：分区规划平面图 ----------

def render_zones(data):
    bg = img_to_data_uri(data.get("base_image"))
    zones = data.get("zones", [])
    W, H = 1000, 640  # viewBox 基准；坐标是百分比，乘以基准
    def X(p): return p / 100 * W
    def Y(p): return p / 100 * H

    bg_layer = ""
    if bg:
        bg_layer = (f'<image href="{bg}" x="0" y="0" width="{W}" height="{H}" '
                    f'preserveAspectRatio="xMidYMid meet" '
                    f'style="filter:grayscale(.55) brightness(1.08);opacity:.55"/>')
    else:
        bg_layer = (f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f0efea"/>'
                    f'<text x="{W/2}" y="{H/2}" text-anchor="middle" fill="#bbb" '
                    f'font-size="16">未提供底图 / no base image</text>')

    polys, labels = [], []
    for z in zones:
        shape = z.get("shape", [])
        if len(shape) < 3:
            continue
        ptstr = " ".join(f"{X(p[0])},{Y(p[1])}" for p in shape)
        color = z.get("color", "#cccccc")
        polys.append(f'<polygon points="{ptstr}" fill="{color}" fill-opacity="0.42" '
                     f'stroke="{color}" stroke-width="2.5" stroke-opacity="0.9"/>')
        lp = z.get("label_pos") or [sum(p[0] for p in shape)/len(shape),
                                     sum(p[1] for p in shape)/len(shape)]
        lx, ly = X(lp[0]), Y(lp[1])
        zid = esc(z.get("id", ""))
        name = esc(z.get("name", ""))
        labels.append(
            f'<g text-anchor="middle">'
            f'<circle cx="{lx}" cy="{ly-16}" r="15" fill="#fff" stroke="{color}" stroke-width="2.5"/>'
            f'<text x="{lx}" y="{ly-11}" font-size="16" font-weight="800" fill="{color}">{zid}</text>'
            f'<rect x="{lx-46}" y="{ly+2}" width="92" height="22" rx="4" fill="#ffffffdd" '
            f'stroke="{color}" stroke-width="1"/>'
            f'<text x="{lx}" y="{ly+17}" font-size="13" font-weight="700" fill="#2b2b2b">{name}</text>'
            f'</g>')

    svg = (f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
           f'{bg_layer}{"".join(polys)}{"".join(labels)}</svg>')

    # 图例
    items = "".join(
        f'<div class="legend-item"><span class="swatch" style="background:{z.get("color","#ccc")}"></span>'
        f'{esc(z.get("id",""))} {esc(z.get("name",""))}'
        + (f' <span style="color:#999">{esc(z.get("name_en",""))}</span>' if z.get("name_en") else "")
        + '</div>'
        for z in zones if len(z.get("shape", [])) >= 3)
    legend = f'<div class="legendbar">{items}</div>'

    note = (f'<div class="note"><b>设计说明：</b>'
            f'依据上传的展厅平面，将空间划分为 {len([z for z in zones if len(z.get("shape",[]))>=3])} '
            f'个功能展区，以不同色块标示。底图为原始平面，半透明色块叠加以保证空间对照清晰。'
            f'{esc(data.get("base_image_note",""))}</div>')

    body = f'<div class="stage">{svg}</div>{legend}{note}'
    return page(data.get("title","展厅分区规划平面图"),
                data.get("subtitle","Plane Layout — Zoning"),
                "平面布局", "PLANE LAYOUT", body)

# ---------- 图 2：参观动线图 ----------

def smooth_path(points, X, Y):
    """简单的 Catmull-Rom 转贝塞尔，生成平滑路径 d 属性"""
    if len(points) < 2:
        return ""
    pts = [(X(p[0]), Y(p[1])) for p in points]
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f} "
    if len(pts) == 2:
        d += f"L {pts[1][0]:.1f} {pts[1][1]:.1f}"
        return d
    for i in range(len(pts) - 1):
        p0 = pts[i-1] if i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[i+1]
        p3 = pts[i+2] if i+2 < len(pts) else p2
        c1x = p1[0] + (p2[0]-p0[0])/6
        c1y = p1[1] + (p2[1]-p0[1])/6
        c2x = p2[0] - (p3[0]-p1[0])/6
        c2y = p2[1] - (p3[1]-p1[1])/6
        d += f"C {c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {p2[0]:.1f} {p2[1]:.1f} "
    return d

def render_flow(data):
    bg = img_to_data_uri(data.get("base_image"))
    flow = data.get("flow", {})
    zones = data.get("zones", [])
    W, H = 1000, 640
    def X(p): return p / 100 * W
    def Y(p): return p / 100 * H

    if bg:
        bg_layer = (f'<image href="{bg}" x="0" y="0" width="{W}" height="{H}" '
                    f'preserveAspectRatio="xMidYMid meet" '
                    f'style="filter:grayscale(.7) brightness(1.12);opacity:.45"/>')
    else:
        bg_layer = f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f0efea"/>'

    # 淡淡的分区色块背景，帮助理解动线穿过哪些区
    zone_fills = ""
    for z in zones:
        shape = z.get("shape", [])
        if len(shape) >= 3:
            ptstr = " ".join(f"{X(p[0])},{Y(p[1])}" for p in shape)
            zone_fills += (f'<polygon points="{ptstr}" fill="{z.get("color","#ccc")}" '
                           f'fill-opacity="0.16"/>')

    defs = """<defs>
      <marker id="arrowP" markerWidth="9" markerHeight="9" refX="6" refY="3"
        orient="auto" markerUnits="strokeWidth">
        <path d="M0,0 L6,3 L0,6 z" fill="var(--primary)"/></marker>
      <marker id="arrowS" markerWidth="9" markerHeight="9" refX="6" refY="3"
        orient="auto" markerUnits="strokeWidth">
        <path d="M0,0 L6,3 L0,6 z" fill="var(--secondary)"/></marker>
    </defs>"""

    paths = ""
    # 疏散动线（先画，垫底）
    for line in flow.get("evacuation", []):
        d = smooth_path(line, X, Y)
        if d:
            paths += (f'<path d="{d}" fill="none" stroke="var(--evac)" stroke-width="3" '
                      f'stroke-dasharray="9 7" stroke-linecap="round"/>')
    # 次动线
    for line in flow.get("secondary", []):
        d = smooth_path(line, X, Y)
        if d:
            paths += (f'<path d="{d}" fill="none" stroke="var(--secondary)" stroke-width="3.5" '
                      f'stroke-linecap="round" marker-end="url(#arrowS)" opacity="0.9"/>')
    # 主动线
    primary = flow.get("primary", [])
    d = smooth_path(primary, X, Y)
    if d:
        paths += (f'<path d="{d}" fill="none" stroke="var(--primary)" stroke-width="5.5" '
                  f'stroke-linecap="round" stroke-linejoin="round" marker-end="url(#arrowP)"/>')
    # 沿主动线打顺序节点
    for i, p in enumerate(primary):
        paths += (f'<circle cx="{X(p[0])}" cy="{Y(p[1])}" r="4.5" fill="#fff" '
                  f'stroke="var(--primary)" stroke-width="2"/>')

    markers = ""
    ent = flow.get("entrance")
    if ent:
        markers += (f'<g><circle cx="{X(ent[0])}" cy="{Y(ent[1])}" r="11" fill="var(--evac)"/>'
                    f'<text x="{X(ent[0])}" y="{Y(ent[1])+4}" text-anchor="middle" '
                    f'font-size="12" font-weight="800" fill="#fff">入</text>'
                    f'<text x="{X(ent[0])}" y="{Y(ent[1])-16}" text-anchor="middle" '
                    f'font-size="12" font-weight="700" fill="var(--evac)">{esc(flow.get("entrance_label","主入口"))}</text></g>')
    ex = flow.get("exit")
    if ex:
        markers += (f'<g><circle cx="{X(ex[0])}" cy="{Y(ex[1])}" r="11" fill="var(--primary)"/>'
                    f'<text x="{X(ex[0])}" y="{Y(ex[1])+4}" text-anchor="middle" '
                    f'font-size="12" font-weight="800" fill="#fff">出</text>'
                    f'<text x="{X(ex[0])}" y="{Y(ex[1])-16}" text-anchor="middle" '
                    f'font-size="12" font-weight="700" fill="var(--primary)">{esc(flow.get("exit_label","出口"))}</text></g>')

    svg = (f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
           f'{defs}{bg_layer}{zone_fills}{paths}{markers}</svg>')

    legend = (
        '<div class="legendbar">'
        '<div class="legend-item"><span class="lineswatch" style="border-top:5px solid var(--primary)"></span>主参观动线</div>'
        '<div class="legend-item"><span class="lineswatch" style="border-top:3.5px solid var(--secondary)"></span>次动线 / 支线</div>'
        '<div class="legend-item"><span class="lineswatch" style="border-top:3px dashed var(--evac)"></span>疏散动线</div>'
        '<div class="legend-item"><span class="swatch" style="background:var(--evac);border-radius:50%;width:14px;height:14px"></span>入口</div>'
        '<div class="legend-item"><span class="swatch" style="background:var(--primary);border-radius:50%;width:14px;height:14px"></span>出口</div>'
        '</div>')

    note = ('<div class="note"><b>设计说明：</b>'
            '主动线（红）自入口贯穿各展区至出口，单向顺滑、不交叉回头；次动线（蓝）通往休息与辅助区域；'
            '疏散动线（绿虚线）指向最近安全出口。动线均落于可通行区域，绕开固定墙体与展柜。</div>')

    body = f'<div class="stage">{svg}</div>{legend}{note}'
    return page(data.get("title","展厅参观动线图"),
                "Visitor Flow", "参观动线", "VISITOR FLOW", body)

# ---------- 图 3：情绪节奏曲线 ----------

def render_emotion(data):
    emo = data.get("emotion", [])
    W, H = 1000, 460
    padL, padR, padT, padB = 70, 40, 50, 90
    n = len(emo)
    if n == 0:
        body = '<div class="stage" style="padding:40px;text-align:center;color:#999">未提供情绪节奏数据</div>'
        return page(data.get("title","体验情绪节奏"),"Experience Rhythm","体验节奏","EXPERIENCE RHYTHM",body)

    plotW = W - padL - padR
    plotH = H - padT - padB
    def X(i): return padL + (plotW * (i/(n-1) if n > 1 else 0.5))
    def Y(v): return padT + plotH * (1 - v/100)

    # 背景分段色带（用各点对应区的色，若 emotion 没色就渐变暖色）
    bands = ""
    seg_w = plotW / n
    palette = ["#fdf2e9","#fae5d3","#f8d7b8","#f5c99e","#f2bb86","#efad6f"]
    for i in range(n):
        c = palette[i % len(palette)]
        bands += (f'<rect x="{padL + i*seg_w:.1f}" y="{padT}" width="{seg_w:.1f}" '
                  f'height="{plotH}" fill="{c}" opacity="0.5"/>')

    # 平滑曲线
    pts = [(X(i), Y(e.get("value",50))) for i,e in enumerate(emo)]
    if n == 1:
        d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    else:
        d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f} "
        for i in range(len(pts)-1):
            p0 = pts[i-1] if i>0 else pts[i]
            p1 = pts[i]; p2 = pts[i+1]
            p3 = pts[i+2] if i+2 < len(pts) else p2
            c1x = p1[0] + (p2[0]-p0[0])/6; c1y = p1[1] + (p2[1]-p0[1])/6
            c2x = p2[0] - (p3[0]-p1[0])/6; c2y = p2[1] - (p3[1]-p1[1])/6
            d += f"C {c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {p2[0]:.1f} {p2[1]:.1f} "

    axis = (f'<line x1="{padL}" y1="{padT+plotH}" x2="{W-padR}" y2="{padT+plotH}" '
            f'stroke="#999" stroke-width="1.5"/>'
            f'<line x1="{padL}" y1="{padT}" x2="{padL}" y2="{padT+plotH}" '
            f'stroke="#999" stroke-width="1.5"/>'
            f'<text x="{padL-10}" y="{padT+8}" text-anchor="end" font-size="11" fill="#999">情绪</text>'
            f'<text x="{padL-10}" y="{padT+plotH}" text-anchor="end" font-size="11" fill="#999">低</text>')

    dots = ""
    for i, e in enumerate(emo):
        x, y = pts[i]
        word = esc(e.get("word",""))
        zone = esc(e.get("zone",""))
        dots += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#fff" '
                 f'stroke="var(--primary)" stroke-width="2.5"/>')
        dots += (f'<text x="{x:.1f}" y="{y-14:.1f}" text-anchor="middle" font-size="14" '
                 f'font-weight="700" fill="var(--primary)">{word}</text>')
        # 区名（竖在底部轴下方）
        dots += (f'<text x="{x:.1f}" y="{padT+plotH+22:.1f}" text-anchor="middle" '
                 f'font-size="12" font-weight="600" fill="#444">{zone}</text>')
        dots += (f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x:.1f}" y2="{padT+plotH:.1f}" '
                 f'stroke="var(--primary)" stroke-width="1" stroke-dasharray="3 3" opacity="0.4"/>')

    curve = f'<path d="{d}" fill="none" stroke="var(--primary)" stroke-width="3.5" stroke-linecap="round"/>'

    svg = (f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
           f'{bands}{axis}{curve}{dots}</svg>')

    note = ('<div class="note"><b>设计说明：</b>'
            '以序厅明亮设计引入，按各展区内容重点对应设置机械互动、数字影像、模型装置、空间造景，'
            '引导观众情绪起伏变化，最终达到"意犹未尽"的观展体验。曲线呈波浪形、张弛有度。</div>')

    body = f'<div class="stage" style="background:#fff">{svg}</div>{note}'
    return page(data.get("title","体验情绪节奏"),
                "Experience Rhythm","体验节奏","EXPERIENCE RHYTHM", body)

# ---------- 图 4：图例与区域说明 ----------

ICON_SVG = {
    "time": '<circle cx="12" cy="12" r="9" fill="none" stroke="#1f3a5f" stroke-width="2"/><path d="M12 7v5l3 2" stroke="#1f3a5f" stroke-width="2" fill="none" stroke-linecap="round"/>',
    "eye": '<path d="M2 12s4-6 10-6 10 6 10 6-4 6-10 6S2 12 2 12z" fill="none" stroke="#1f3a5f" stroke-width="2"/><circle cx="12" cy="12" r="2.5" fill="#1f3a5f"/>',
    "text": '<rect x="5" y="4" width="14" height="16" rx="2" fill="none" stroke="#1f3a5f" stroke-width="2"/><path d="M8 9h8M8 13h8M8 17h5" stroke="#1f3a5f" stroke-width="1.6" stroke-linecap="round"/>',
    "exhibit": '<path d="M12 3l7 4v6c0 4-3 7-7 8-4-1-7-4-7-8V7z" fill="none" stroke="#1f3a5f" stroke-width="2"/>',
    "route": '<path d="M5 19c8 0 6-14 14-14" fill="none" stroke="#1f3a5f" stroke-width="2" stroke-dasharray="3 3"/><circle cx="5" cy="19" r="2.5" fill="#1f3a5f"/>',
    "info": '<circle cx="12" cy="12" r="9" fill="none" stroke="#1f3a5f" stroke-width="2"/><path d="M12 11v5M12 8h.01" stroke="#1f3a5f" stroke-width="2" stroke-linecap="round"/>',
}

def render_legend(data):
    zones = data.get("zones", [])
    icons = data.get("legend_icons", [])

    # 区域内容卡片
    cards = ""
    for z in zones:
        color = z.get("color", "#ccc")
        items = z.get("items", [])
        items_html = "".join(f'<li>{esc(it)}</li>' for it in items) or '<li style="color:#aaa">（待补充展项）</li>'
        emo = f'<span class="emo">情绪：{esc(z.get("emotion_word",""))}</span>' if z.get("emotion_word") else ""
        cards += (
            f'<div class="zcard" style="border-top:5px solid {color}">'
            f'<div class="zhead"><span class="zid" style="background:{color}">{esc(z.get("id",""))}</span>'
            f'<div><div class="zname">{esc(z.get("name",""))}</div>'
            f'<div class="zen">{esc(z.get("name_en",""))}</div></div>{emo}</div>'
            f'<ul>{items_html}</ul></div>')

    icon_bar = ""
    if icons:
        chips = ""
        for ic in icons:
            svg_inner = ICON_SVG.get(ic.get("icon","info"), ICON_SVG["info"])
            chips += (f'<div class="legend-item">'
                      f'<svg width="22" height="22" viewBox="0 0 24 24">{svg_inner}</svg>'
                      f'<span>{esc(ic.get("label",""))}</span></div>')
        icon_bar = (f'<div style="margin-bottom:18px"><div class="subhead">图标释义 / Icon Legend</div>'
                    f'<div class="legendbar">{chips}</div></div>')

    # 色块图例
    sw = "".join(
        f'<div class="legend-item"><span class="swatch" style="background:{z.get("color","#ccc")}"></span>'
        f'{esc(z.get("id",""))} {esc(z.get("name",""))}</div>'
        for z in zones)
    color_legend = (f'<div style="margin-bottom:18px"><div class="subhead">分区色块图例 / Color Zones</div>'
                    f'<div class="legendbar">{sw}</div></div>')

    extra_css = """
    .subhead{font-size:13px;font-weight:700;color:var(--line);letter-spacing:1px;margin-bottom:8px;}
    .cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:6px;}
    .zcard{background:#fff;border:1px solid #ececec;border-radius:8px;padding:14px 16px;box-shadow:0 2px 8px rgba(0,0,0,.03);}
    .zhead{display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap;}
    .zid{width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;
         color:#fff;font-weight:800;font-size:15px;flex:none;}
    .zname{font-size:16px;font-weight:700;}
    .zen{font-size:10px;color:#999;letter-spacing:1px;text-transform:uppercase;}
    .emo{margin-left:auto;font-size:11px;color:#fff;background:var(--primary);padding:2px 8px;border-radius:10px;}
    .zcard ul{list-style:none;}
    .zcard li{font-size:13px;color:#444;padding:3px 0 3px 14px;position:relative;border-bottom:1px dashed #f0f0f0;}
    .zcard li:before{content:"";position:absolute;left:0;top:10px;width:6px;height:6px;border-radius:50%;background:#ccc;}
    .zcard li:last-child{border-bottom:none;}
    """
    body = (f'{color_legend}{icon_bar}'
            f'<div class="subhead">各展区内容点位 / Zone Contents</div>'
            f'<div class="cards">{cards}</div>'
            f'<div class="note"><b>说明：</b>本页汇总分区色块图例、图标释义与各展区展项点位，'
            f'与分区平面图、动线图配套使用。</div>')
    return page(data.get("title","图例与区域内容说明"),
                "Legend & Zone Contents","内容点位","CONTENT POINTS", body, extra_css)

# ---------- 索引页 ----------

def render_index(data, files):
    title = esc(data.get("title","展厅展陈规划方案"))
    cards = ""
    labels = {"01":"分区规划平面图","02":"参观动线图","03":"体验情绪节奏","04":"图例与区域说明"}
    for key, fname in files:
        cards += (f'<a class="navcard" href="{esc(fname)}" target="_blank">'
                  f'<div class="nk">{esc(key)}</div><div class="nl">{esc(labels.get(key,fname))}</div>'
                  f'<div class="nf">{esc(fname)}</div></a>')
    extra_css = """
    .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px;margin-top:8px;}
    .navcard{display:block;text-decoration:none;color:inherit;background:#fff;border:1px solid #e6e4dd;
      border-radius:10px;padding:22px 20px;transition:.15s;box-shadow:0 2px 10px rgba(0,0,0,.04);}
    .navcard:hover{transform:translateY(-3px);box-shadow:0 10px 24px rgba(0,0,0,.08);border-color:var(--line);}
    .nk{font-size:34px;font-weight:800;color:var(--line);opacity:.25;line-height:1;}
    .nl{font-size:17px;font-weight:700;margin-top:6px;}
    .nf{font-size:11px;color:#aaa;margin-top:8px;}
    """
    body = (f'<p style="color:#666;margin-bottom:10px">本方案包含以下成套图纸，点击查看：</p>'
            f'<div class="grid">{cards}</div>')
    return page(title, data.get("subtitle","Exhibition Layout Plan"),
                "规划方案", "LAYOUT PLAN", body, extra_css)

# ---------- 主流程 ----------

RENDERERS = {
    "1": ("01_分区规划平面图.html", render_zones),
    "2": ("02_参观动线图.html", render_flow),
    "3": ("03_情绪节奏曲线.html", render_emotion),
    "4": ("04_图例与区域说明.html", render_legend),
}

def main():
    ap = argparse.ArgumentParser(description="展览展厅规划出图")
    ap.add_argument("--data", required=True, help="规划数据 JSON 路径")
    ap.add_argument("--out", required=True, help="输出目录")
    ap.add_argument("--only", default="1,2,3,4", help="只出指定图，逗号分隔，如 1,2")
    args = ap.parse_args()

    data = load_data(args.data)
    os.makedirs(args.out, exist_ok=True)
    which = [w.strip() for w in args.only.split(",") if w.strip() in RENDERERS]

    produced = []
    for w in which:
        fname, fn = RENDERERS[w]
        html_out = fn(data)
        path = os.path.join(args.out, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html_out)
        produced.append(("0"+w, fname))
        print(f"[ok] {path}")

    # 索引页
    idx_html = render_index(data, produced)
    idx_path = os.path.join(args.out, "index.html")
    with open(idx_path, "w", encoding="utf-8") as f:
        f.write(idx_html)
    print(f"[ok] {idx_path}")
    print(f"\n完成：共 {len(produced)} 张图 + 索引页，输出至 {args.out}")

if __name__ == "__main__":
    main()
