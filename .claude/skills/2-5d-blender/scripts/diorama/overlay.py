#!/usr/bin/env python3
"""2D overlay for the diorama style: pill captions with word highlight, labels, watermark.

Runs in the project venv (Pillow), not inside Blender. The 3D render is done by
render_blender.py; this module composites the 2D layer onto finished frames and
builds contact sheets. Design coordinates are 1080x1920; every position is
scaled by image_width / 1080 so draft frames (540x960) line up exactly.
"""
import json, os, re

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920

# Font fallbacks: rounded bold sans preferred, then Arial/Bold, DejaVu, Pillow default.
_FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/ARLRDBD.TTF",
    "C:/Windows/Fonts/arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]

COLORS = {
    "cyan": (92, 225, 230),
    "yellow": (255, 200, 87),
    "white": (255, 255, 255),
}
_BG = (15, 18, 24)
_FONT_PATH = None
_FONT_CACHE = {}


def _find_font():
    global _FONT_PATH
    if _FONT_PATH is None:
        _FONT_PATH = next((p for p in _FONT_CANDIDATES if os.path.exists(p)), "")
    return _FONT_PATH


def get_font(size):
    size = max(8, int(round(size)))
    if size in _FONT_CACHE:
        return _FONT_CACHE[size]
    path = _find_font()
    if path:
        f = ImageFont.truetype(path, size)
    else:
        try:
            f = ImageFont.load_default(size)
        except TypeError:
            f = ImageFont.load_default()
    _FONT_CACHE[size] = f
    return f


def _color(c):
    if isinstance(c, str):
        c = c.strip()
        if c.lower() in COLORS:
            return COLORS[c.lower()]
        c = c.lstrip("#")
        if len(c) == 6:
            return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    if isinstance(c, (tuple, list)) and len(c) >= 3:
        return tuple(int(x) for x in c[:3])
    return (255, 255, 255)


def build_chunks(tempo, fps=30, max_words=6, max_chars=38):
    """Split the voiced sentences into short pill captions with word timings.

    tempo is PROJECT/som/tempo.json from `short.py voice` (palavras + falas).
    Returns [{q0, q1, words: [(text, start_frame, end_frame)], active_from}].
    """
    palavras = tempo.get("palavras") or []
    falas = tempo.get("falas") or []
    out = []
    for si, sent in enumerate(palavras):
        if not sent:
            continue
        sent_start = float(falas[si][0]) if si < len(falas) else float(sent[0][1])
        sent_end = float(falas[si][1]) if si < len(falas) else None
        if sent_end is None:
            sent_end = float(sent[-1][1]) + 0.35
        words = []
        for wi, item in enumerate(sent):
            w = str(item[0])
            t0 = float(item[1])
            t1 = float(sent[wi + 1][1]) if wi + 1 < len(sent) else (sent_end + 0.12)
            words.append([w, t0, t1])
        # group words into pill chunks
        chunks = []
        cur = []
        for w in words:
            add_len = len(w[0]) + (1 if cur else 0)
            cur_len = sum(len(x[0]) for x in cur) + len(cur) + add_len
            if cur and (len(cur) >= max_words or cur_len > max_chars):
                chunks.append(cur)
                cur = [w]
            else:
                cur.append(w)
        if cur:
            chunks.append(cur)
        for ci, cw in enumerate(chunks):
            q0 = max(0, int(round(cw[0][1] * fps)) - 1)
            if ci + 1 < len(chunks):
                q1 = max(q0 + 4, int(round(chunks[ci + 1][0][1] * fps)) - 1)
            else:
                q1 = max(q0 + 4, int(round(sent_end * fps)) + 4)
            chunk_words = [(w[0], int(round(w[1] * fps)), int(round(w[2] * fps))) for w in cw]
            out.append(dict(q0=q0, q1=q1, words=chunk_words))
    # close small gaps between adjacent chunks of the same sentence
    for i in range(len(out) - 1):
        if out[i]["q1"] < out[i + 1]["q0"] <= out[i]["q1"] + 6:
            out[i]["q1"] = out[i + 1]["q0"]
    return out


def _active_words(chunk, q):
    """Words that are being spoken at frame q (keeps previous word lit through gaps)."""
    active = None
    for i, (_, f0, f1) in enumerate(chunk["words"]):
        if q >= f0:
            active = i
    return active


def _draw_caption(layer, chunk, q, k):
    draw = ImageDraw.Draw(layer)
    words = chunk["words"]
    active = _active_words(chunk, q)
    size = 46 * k
    ref = _find_font()
    while True:
        f = get_font(size)
        widths = [draw.textlength(w[0], font=f) for w in words]
        space = draw.textlength(" ", font=f)
        total = sum(widths) + space * (len(words) - 1)
        if total <= 0.82 * W * k or size <= 26 * k:
            break
        size *= 0.92
    pad_x, pad_y = 34 * k, 20 * k
    pill_w = total + 2 * pad_x
    pill_h = size + 2 * pad_y
    cx, cy = (W * k) / 2.0, 0.135 * H * k
    x0, y0 = cx - pill_w / 2.0, cy - pill_h / 2.0
    draw.rounded_rectangle((x0, y0, x0 + pill_w, y0 + pill_h), radius=pill_h / 2.0,
                           fill=(*_BG, 168))
    x = x0 + pad_x
    for i, (txt, _, _) in enumerate(words):
        is_active = (active is not None and i == active)
        col = (255, 255, 255, 255) if is_active else (235, 240, 246, 132)
        draw.text((x, cy - size * 0.06), txt, font=f, fill=col, anchor="lm")
        x += widths[i] + space


def _draw_label(layer, lab, q, k):
    q0, q1 = lab.get("q0", 0), lab.get("q1", 10 ** 9)
    if not (q0 <= q < q1):
        return
    fade = 7
    a = 1.0
    if q < q0 + fade:
        a = (q - q0 + 1) / float(fade + 1)
    if q > q1 - fade:
        a = min(a, (q1 - q) / float(fade + 1))
    a = max(0.0, min(1.0, a))
    col = _color(lab.get("color", "cyan"))
    draw = ImageDraw.Draw(layer)
    txt = lab.get("text", "")
    sub = lab.get("sub") or ""
    size = lab.get("size", 38) * k
    f = get_font(size)
    fs = get_font(size * 0.78)
    tw = draw.textlength(txt, font=f)
    sw = draw.textlength(sub, font=fs) if sub else 0
    gap = 12 * k if sub else 0
    pad_x, pad_y = 26 * k, 14 * k
    box_w = tw + gap + sw + 2 * pad_x
    box_h = size + 2 * pad_y
    cx, cy = lab.get("xy", (W / 2, 1500))[0] * k, lab.get("xy", (W / 2, 1500))[1] * k
    x0, y0 = cx - box_w / 2.0, cy - box_h / 2.0
    # optional leader line drawn under the pill (dark halo + coloured stroke + dot)
    if lab.get("line_to"):
        tx, ty = lab["line_to"][0] * k, lab["line_to"][1] * k
        lw = max(3, int(round(5 * k)))
        draw.line((cx, cy, tx, ty), fill=(*_BG, int(150 * a)), width=lw + max(3, int(4 * k)))
        draw.line((cx, cy, tx, ty), fill=(*col, int(230 * a)), width=lw)
        r = 9 * k
        draw.ellipse((tx - r, ty - r, tx + r, ty + r), fill=(*col, int(240 * a)),
                     outline=(*_BG, int(180 * a)), width=max(2, int(2 * k)))
    draw.rounded_rectangle((x0, y0, x0 + box_w, y0 + box_h), radius=12 * k,
                           fill=(*_BG, int(200 * a)))
    base_y = cy - size * 0.06
    draw.text((x0 + pad_x, base_y), txt, font=f, fill=(*col, int(255 * a)), anchor="lm")
    if sub:
        draw.text((x0 + pad_x + tw + gap, base_y + size * 0.18), sub, font=fs,
                  fill=(*col, int(230 * a)), anchor="lm")


def _draw_watermark(layer, text, k):
    if not text:
        return
    draw = ImageDraw.Draw(layer)
    f = get_font(24 * k)
    draw.text(((W * k) / 2.0, 0.958 * H * k), text, font=f, fill=(255, 255, 255, 92),
              anchor="mm")


def composite_image(img_path, out_path, q, chunks, labels, watermark, quality=92):
    """Open a rendered frame, draw the 2D layer, save as JPEG."""
    base = Image.open(img_path).convert("RGBA")
    k = base.width / float(W)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    for lab in labels or []:
        _draw_label(layer, lab, q, k)
    for ch in chunks:
        if ch["q0"] <= q < ch["q1"]:
            _draw_caption(layer, ch, q, k)
            break
    _draw_watermark(layer, watermark, k)
    out = Image.alpha_composite(base, layer).convert("RGB")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    out.save(out_path, quality=quality)


def sheet(items, out_path, cols=6, tile_w=270):
    """items: [(caption, image_path), ...] -> contact sheet JPEG."""
    tiles = []
    for cap, path in items:
        if not os.path.exists(path):
            continue
        im = Image.open(path).convert("RGB")
        th = int(round(tile_w * im.height / float(im.width)))
        im = im.resize((tile_w, th), Image.Resampling.LANCZOS)
        d = ImageDraw.Draw(im)
        f = get_font(max(12, tile_w // 14))
        d.rectangle((0, 0, tile_w, f.size + 8), fill=(0, 0, 0))
        d.text((6, 4), cap, font=f, fill=(255, 255, 255))
        tiles.append(im)
    if not tiles:
        return False
    tw, th = tiles[0].size
    cols = min(cols, len(tiles))
    rows = (len(tiles) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * tw, rows * th), (0, 0, 0))
    for i, t in enumerate(tiles):
        canvas.paste(t, ((i % cols) * tw, (i // cols) * th))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path, quality=92)
    return True


def load_timing(project):
    p = os.path.join(project, "som", "tempo.json")
    if not os.path.exists(p):
        return {}
    return json.load(open(p, encoding="utf-8"))


def load_shots(project):
    """Import PROJECT/shots.py without Blender (only its data: LABELS, WATERMARK, NQ)."""
    import importlib.util, sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    if project not in sys.path:
        sys.path.insert(0, project)
    spec = importlib.util.spec_from_file_location("project_shots", os.path.join(project, "shots.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
