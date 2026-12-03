#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ITEMS = [
    {"id": "01", "file": "01_hello.png", "caption": "你好呀～", "action": "挥手，微笑，折扇收起"},
    {"id": "02", "file": "02_roger.png", "caption": "收到！", "action": "右手比OK，认真点头"},
    {"id": "03", "file": "03_nice.png", "caption": "干得漂亮", "action": "竖大拇指，得意"},
    {"id": "04", "file": "04_speechless.png", "caption": "无语", "action": "半月眼，手扶帽檐，无语"},
    {"id": "05", "file": "05_humph.png", "caption": "哼！", "action": "鼓脸抱胸，扭头"},
    {"id": "06", "file": "06_cry.png", "caption": "呜呜", "action": "泪眼，折扇挡半张脸"},
    {"id": "07", "file": "07_eh.png", "caption": "诶？", "action": "歪头，头顶问号，锦囊举起"},
    {"id": "08", "file": "08_online.png", "caption": "在吗？", "action": "探身向前，轻敲空气"},
    {"id": "09", "file": "09_slack.png", "caption": "摸鱼中", "action": "趴姿，头顶小鱼，慵懒"},
    {"id": "10", "file": "10_milktea.png", "caption": "请你喝奶茶", "action": "双手捧奶茶，开心"},
    {"id": "11", "file": "11_goodnight.png", "caption": "晚安", "action": "揉眼，月亮符号，困倦"},
    {"id": "12", "file": "12_ojousama.png", "caption": "大小姐驾到", "action": "折扇展开，叉腰，气场全开"},
]

FONT_CANDIDATES = [
    (Path.home() / ".local/share/fonts/msyhbd.ttc", 0),
    (Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"), 0),
]
NAVY = (27, 42, 94, 255)


def load_font(size):
    for path, index in FONT_CANDIDATES:
        if path.exists():
            return ImageFont.truetype(str(path), size, index=index)
    raise FileNotFoundError("No CJK bold font found")


def chroma_key(im):
    arr = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w, _ = arr.shape
    ps = max(4, min(h, w) // 20)
    patches = [arr[:ps, :ps], arr[:ps, -ps:], arr[-ps:, :ps], arr[-ps:, -ps:]]
    key = np.median(np.concatenate([p.reshape(-1, 3) for p in patches]), axis=0)
    dist = np.linalg.norm(arr - key, axis=2)

    r, g, b = arr[..., 0] / 255.0, arr[..., 1] / 255.0, arr[..., 2] / 255.0
    mx = arr.max(axis=2) / 255.0
    mn = arr.min(axis=2) / 255.0
    df = mx - mn + 1e-6
    hue = np.zeros_like(mx)
    m = mx == r
    hue[m] = ((g[m] - b[m]) / df[m]) % 6
    m = (mx == g) & (mx != r)
    hue[m] = ((b[m] - r[m]) / df[m]) + 2
    m = (mx == b) & (mx != r) & (mx != g)
    hue[m] = ((r[m] - g[m]) / df[m]) + 4
    hue *= 60
    sat = df / (mx + 1e-6)
    greenish = (hue >= 70) & (hue <= 160) & (sat > 0.30) & (mx > 0.18)
    bg = greenish | (dist < 70)

    alpha = Image.fromarray(((~bg) * 255).astype(np.uint8), "L")
    alpha = alpha.filter(ImageFilter.MaxFilter(5))
    alpha = alpha.filter(ImageFilter.MinFilter(3))
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.0))

    a = np.asarray(alpha).astype(np.float32) / 255.0
    g2 = np.minimum(g * 255.0, np.maximum(r, b) * 255.0)
    arr[..., 1] = np.where(a > 0.02, g2, arr[..., 1])
    rgba = np.dstack([np.clip(arr, 0, 255), a * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def trim_and_frame(im):
    arr = np.asarray(im)
    ys, xs = np.where(arr[..., 3] > 24)
    if len(xs) == 0:
        return im.resize((1024, 1024), Image.LANCZOS)
    pad = int(max(im.size) * 0.02)
    box = (
        max(0, xs.min() - pad),
        max(0, ys.min() - pad),
        min(im.width, xs.max() + pad + 1),
        min(im.height, ys.max() + pad + 1),
    )
    crop = im.crop(box)
    side = int(max(crop.size) * 1.22)
    canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    x = (side - crop.width) // 2
    y = side - crop.height - int(side * 0.04)
    canvas.paste(crop, (x, y), crop)
    return canvas.resize((1024, 1024), Image.LANCZOS)


def add_caption(im, caption):
    draw = ImageDraw.Draw(im)
    max_w = int(im.width * 0.86)
    size = 108
    while size > 44:
        font = load_font(size)
        box = draw.textbbox((0, 0), caption, font=font, stroke_width=size // 12)
        if box[2] - box[0] <= max_w:
            break
        size -= 4
    stroke = max(4, size // 12)
    box = draw.textbbox((0, 0), caption, font=font, stroke_width=stroke)
    x = (im.width - (box[2] - box[0])) // 2 - box[0]
    y = int(im.height * 0.045) - box[1]
    draw.text((x + 3, y + 5), caption, font=font, fill=(0, 0, 0, 110),
              stroke_width=stroke, stroke_fill=(0, 0, 0, 110))
    draw.text((x, y), caption, font=font, fill=(255, 255, 255, 255),
              stroke_width=stroke, stroke_fill=NAVY)
    return im


def checkerboard(size, square=24):
    bg = Image.new("RGB", (size, size), (255, 255, 255))
    d = ImageDraw.Draw(bg)
    for y in range(0, size, square):
        for x in range(0, size, square):
            if ((x // square) + (y // square)) % 2:
                d.rectangle([x, y, x + square - 1, y + square - 1], fill=(226, 233, 246))
    return bg.convert("RGBA")


def build_sheet(root, files, out_path, dark=False):
    cols, rows = 4, 3
    cell_w, cell_h = 400, 450
    margin, title_h, footer_h = 40, 110, 70
    width = margin * 2 + cell_w * cols
    height = title_h + cell_h * rows + footer_h
    bg_color = (30, 32, 40) if dark else (245, 248, 255)
    sheet = Image.new("RGB", (width, height), bg_color)
    d = ImageDraw.Draw(sheet)

    title_font = load_font(44)
    cap_font = load_font(30)
    small_font = load_font(22)
    title_color = (255, 255, 255) if dark else (27, 42, 94)
    cap_color = (255, 255, 255) if dark else (30, 42, 80)
    d.text((margin, 32), "千问娘 · 大小姐日常", font=title_font, fill=title_color)

    for i, item in enumerate(ITEMS):
        col, row = i % cols, i // cols
        cx = margin + col * cell_w
        cy = title_h + row * cell_h
        thumb_size = 340
        if dark:
            tile = Image.new("RGBA", (thumb_size, thumb_size), (24, 26, 32, 255))
        else:
            tile = checkerboard(thumb_size)
        img = files[item["file"]].copy()
        img.thumbnail((thumb_size, thumb_size), Image.LANCZOS)
        ox = (thumb_size - img.width) // 2
        oy = (thumb_size - img.height) // 2
        tile.alpha_composite(img, (ox, oy))
        sheet.paste(tile.convert("RGB"), (cx + (cell_w - thumb_size) // 2, cy))
        d.text((cx + cell_w // 2, cy + thumb_size + 16), item["caption"],
               font=cap_font, fill=cap_color, anchor="ma")

    credit = "角色形象 © ZipZipPipe（胖次狐） · 个人非商业二创 · 设定参考 lmy414/ai-chan-sheets (CC BY-NC-SA 4.0)"
    d.text((width // 2, height - 44), credit, font=small_font,
           fill=(210, 216, 232) if dark else (90, 100, 130), anchor="ma")
    sheet.save(out_path, optimize=True)
    return out_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    args = parser.parse_args()
    root = Path(args.root)
    raw = root / "raw"
    out = root / "out"
    docs = root / "docs"
    docs.mkdir(exist_ok=True)
    for sub in ("1024", "512", "240"):
        (out / sub).mkdir(parents=True, exist_ok=True)

    resources = {}
    res_path = root / "resources.json"
    if res_path.exists():
        resources = json.loads(res_path.read_text())

    missing = [it["file"] for it in ITEMS if not (raw / it["file"]).exists()]
    if missing:
        raise SystemExit(f"Missing raw images: {', '.join(missing)}")

    files = {}
    manifest = []
    for item in ITEMS:
        src = raw / item["file"]
        im = Image.open(src).convert("RGBA")
        if np.asarray(im)[..., 3].min() > 250:
            im = chroma_key(im)
        im = trim_and_frame(im)
        im = add_caption(im, item["caption"])
        files[item["file"]] = im
        im.save(out / "1024" / item["file"], optimize=True)
        im.resize((512, 512), Image.LANCZOS).save(out / "512" / item["file"], optimize=True)
        small = im.resize((240, 240), Image.LANCZOS)
        small.save(out / "240" / item["file"], optimize=True)
        manifest.append({
            "id": item["id"],
            "file": item["file"],
            "caption": item["caption"],
            "action": item["action"],
            "resource_id": resources.get(item["file"]),
        })

    (root / "captions.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    build_sheet(root, files, docs / "contact-sheet.png", dark=False)
    build_sheet(root, files, docs / "alpha-check-dark.png", dark=True)
    print(f"Built {len(manifest)} stickers in {out}")


if __name__ == "__main__":
    main()