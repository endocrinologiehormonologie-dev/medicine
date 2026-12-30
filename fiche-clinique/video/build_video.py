# -*- coding: utf-8 -*-
"""
Génère un vidéo-clip de présentation clinique (Ken Burns, timeline animée,
sous-titres SRT, musique douce) à partir de narration.json + narr_sXX.mp3.

Usage :
  .venv/bin/python fiche-clinique/video/build_video.py --audio-only
  .venv/bin/python fiche-clinique/video/build_video.py --fps 30 --range 1-5 --prefix final/part1
  .venv/bin/python fiche-clinique/video/build_video.py --fps 30 --range 6-end --prefix final/part2
  .venv/bin/python fiche-clinique/video/build_video.py --mux
Sortie : fiche-clinique/video/final/VIDEO_CLINIQUE_CHONDROSARCOME_AMMOUR_FARIDA.mp4
"""
import argparse, json, math, os, subprocess, sys, wave
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # fiche-clinique/
VID = os.path.join(ROOT, "video")
FF = __import__("imageio_ffmpeg").get_ffmpeg_exe()
W, H = 1920, 1080
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
OUT_SCALE = 1.0  # set from CLI

# ---------------------------------------------------------------- palette
BG_TOP = (9, 22, 42); BG_BOT = (17, 37, 66)
ACCENT = (46, 196, 182)
ACCENT2 = (79, 163, 227)
TEXT = (226, 236, 248)
MUTED = (150, 170, 196)
CHIP_BG = (46, 196, 182)

def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)

def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w_
    if cur: lines.append(cur)
    return lines

def make_background():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        c = tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT))
        d.line([(0, y), (W, y)], fill=c)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for x in range(0, W, 96):
        gd.line([(x, 0), (x, H)], fill=(255, 255, 255, 7))
    for y in range(0, H, 96):
        gd.line([(0, y), (W, y)], fill=(255, 255, 255, 7))
    img = Image.alpha_composite(img.convert("RGBA"), g)
    v = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(v)
    vd.ellipse([-300, -220, W + 300, H + 260], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(180))
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 110))
    img = Image.composite(img.convert("RGBA"), dark, v)
    return img.convert("RGB")

BG = None

def logo_chip(height=64):
    logo = Image.open(os.path.join(ROOT, "assets", "logo_ehu.png")).convert("RGB")
    lw = int(height * 1.6)
    logo = logo.resize((lw, height))
    chip = Image.new("RGBA", (lw + 24, height + 16), (255, 255, 255, 235))
    chip.paste(logo, (12, 8))
    return chip

# ---------------------------------------------------------------- numpy blending
def to_np(img):
    return np.array(img.convert("RGBA"))

def blend_region(frame, ov_np, x, y, gain=1.0):
    """alpha-blend RGBA numpy overlay onto uint8 RGB frame at (x, y)."""
    h, w = ov_np.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = ov_np[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (sub[..., 3].astype(np.float32) / 255.0) * gain
    reg = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (sub[..., :3] * a[..., None] + reg * (1 - a[..., None])).astype(np.uint8)

# ---------------------------------------------------------------- ken burns (contain-fit)
def load_kb(path):
    im = Image.open(os.path.join(ROOT, path)).convert("RGB")
    npim = np.array(im)
    h, w = npim.shape[:2]
    scale = max(1.0, 1600 / max(w, h))
    if scale != 1.0:
        npim = cv2.resize(npim, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_CUBIC)
    return npim

def kb_contain(kb, t, z0, z1, bw, bh):
    """zoomed crop, contain-fit into (bw, bh) canvas, no distortion."""
    h, w = kb.shape[:2]
    z = z0 + (z1 - z0) * t
    cw = max(64, int(w / z)); ch = max(64, int(h / z))
    cx = (w - cw) // 2; cy = (h - ch) // 2
    # slight drift for life
    dx = int((w - cw) * 0.06 * t); dy = int((h - ch) * -0.05 * t)
    cx = int(np.clip(cx + dx, 0, w - cw)); cy = int(np.clip(cy + dy, 0, h - ch))
    crop = kb[cy:cy + ch, cx:cx + cw]
    s = min(bw / cw, bh / ch)
    rw, rh = max(1, int(cw * s)), max(1, int(ch * s))
    small = cv2.resize(crop, (rw, rh), interpolation=cv2.INTER_AREA)
    canvas = np.full((bh, bw, 3), (10, 22, 42), np.uint8)
    y0 = (bh - rh) // 2; x0 = (bw - rw) // 2
    canvas[y0:y0 + rh, x0:x0 + rw] = small
    return canvas

def ease(t):
    return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- small raster helpers
def rounded(draw, box, r, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def make_chip(text, fnt, pad=14):
    tmp = Image.new("RGBA", (10, 10)); td = ImageDraw.Draw(tmp)
    tw = td.textlength(text, font=fnt)
    img = Image.new("RGBA", (int(tw + pad * 2), fnt.size + pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rounded(d, (0, 0, img.width - 1, img.height - 1), img.height // 2 - 2, fill=CHIP_BG + (255,))
    d.text((pad, pad // 2 - 3), text, font=fnt, fill=(6, 18, 34, 255))
    return img

def bullet_line(text, fnt, maxw, idx):
    d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines = wrap(d0, text, fnt, maxw - 34)
    lh = int(fnt.size * 1.42)
    h = lh * len(lines)
    img = Image.new("RGBA", (maxw, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = ACCENT if idx % 2 == 0 else ACCENT2
    rounded(d, (0, 6, 10, h - 8), 5, fill=col + (255,))
    y = (h - lh * len(lines)) // 2
    for i, ln in enumerate(lines):
        d.text((28, y + i * lh - 4), ln, font=fnt, fill=TEXT)
    return to_np(img), h + 14

def corner_mask(bw, bh, r=16):
    m = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, bh - 1), r, fill=255)
    return np.array(m).astype(np.float32)[..., None] / 255.0

def paste_media(frame, media, mask, x, y):
    bh, bw = mask.shape[:2]
    reg = frame[y:y + bh, x:x + bw].astype(np.float32)
    m = mask * 1.0
    frame[y:y + bh, x:x + bw] = (media * m + reg * (1 - m)).astype(np.uint8)

# ---------------------------------------------------------------- scene renderer
PAD_END = 1.6

def prebuild_static(seg, meta):
    """BG + chip + title + borders (everything that never moves)."""
    st = BG.copy().convert("RGBA")
    d = ImageDraw.Draw(st)
    d.line([(60, 64), (W - 60, 64)], fill=(255, 255, 255, 40), width=2)
    return st, d

def render_scene(seg, meta, dur, idx, total, fps, out):
    scene = seg["scene"]
    img_paths = seg["images"]
    f_chip = font(26, True); f_title = font(48, True); f_bul = font(29)
    f_tl_date = font(24, True); f_tl_txt = font(21)
    n = int(dur * fps)
    speak_frac = max(0.2, (dur - PAD_END) / dur)

    static, d = prebuild_static(seg, meta)
    bullets_np = None; bx = None; kb = None; kb2 = None; ix = None; media_x = None
    tl_items = None

    if scene in ("split", "imaging", "steps"):
        kb = load_kb(img_paths[0])
        kb2 = load_kb(img_paths[1]) if scene == "imaging" and len(img_paths) > 1 else None
        kb_list = None
        if scene == "steps" and len(img_paths) == len(seg["bullets"]):
            kb_list = [load_kb(p) for p in img_paths]
    elif scene == "title":
        kb = load_kb(img_paths[0])
    elif scene == "timeline":
        kb = None

    if scene == "split":
        bx = (60, 120, 1120, 930)
        cx0 = 1180; cwid = 680
    elif scene == "imaging":
        bx = (60, 120, 1060, 930)
        cx0 = 1120; cwid = 720
    elif scene == "steps":
        bx = (60, 120, 1000, 930)
        cx0 = 1060; cwid = 780

    if scene in ("split", "imaging", "steps"):
        rounded(d, (bx[0] - 6, bx[1] - 6, bx[2] + 6, bx[3] + 6), 18,
                outline=(255, 255, 255, 60), width=2)
        chip = to_np(make_chip(seg["chip"], f_chip))
        static.alpha_composite(Image.fromarray(chip), (cx0, 130))
        ty = 130 + chip.shape[0] + 24
        for ln in wrap(d, seg["title"], f_title, cwid):
            d.text((cx0, ty), ln, font=f_title, fill=TEXT)
            ty += 56
        ty += 26
        bullets_np = [bullet_line(b, f_bul, cwid, i) for i, b in enumerate(seg["bullets"])]
        if kb2 is not None:
            bh_tot = sum(h for _, h in bullets_np)
            iy = max(ty + bh_tot + 16, 600)
            ih = min(320, 945 - iy)
            ix = (cx0, iy, cx0 + 680, iy + ih)
        media_mask = corner_mask(bx[2] - bx[0], bx[3] - bx[1], 14)

    elif scene == "timeline":
        chip = to_np(make_chip(seg["chip"], f_chip))
        static.alpha_composite(Image.fromarray(chip), (60, 96))
        ty = 96 + chip.shape[0] + 18
        d.text((60, ty), seg["title"], font=f_title, fill=TEXT)
        tl_items = []
        liy = 640
        x0, x1 = 140, W - 140
        d0 = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        for ii, it in enumerate(seg["bullets"]):
            col = ACCENT if ii % 2 == 0 else ACCENT2
            lines = wrap(d0, it["t"], f_tl_txt, 300)
            bh = int(len(lines) * f_tl_txt.size * 1.4) + 34
            boxh = bh + 40
            bw = 360
            img = Image.new("RGBA", (bw, boxh), (0, 0, 0, 0))
            dd = ImageDraw.Draw(img)
            rounded(dd, (0, 0, bw - 1, boxh - 1), 12, fill=(10, 24, 45, 235),
                    outline=col + (255,), width=2)
            cy = 14
            dd.text((bw // 2, cy + 6), it["d"], font=f_tl_date, fill=col, anchor="mm")
            cy += 32
            for ln in lines:
                dd.text((bw // 2, cy + f_tl_txt.size // 2), ln, font=f_tl_txt,
                        fill=TEXT, anchor="mm")
                cy += int(f_tl_txt.size * 1.4)
            tl_items.append((ii, to_np(img), x0 + int((x1 - x0) * ii / (len(seg["bullets"]) - 1)),
                             liy - 26 - boxh if ii % 2 == 0 else liy + 26, liy, ii % 2 == 0, col))

    buf = np.array(static.convert("RGB"))

    # footer strip (RGBA) prebuilt
    foot_img = Image.new("RGBA", (W, 130), (0, 0, 0, 0))
    fd = ImageDraw.Draw(foot_img)
    lc = logo_chip(56)
    foot_img.alpha_composite(lc, (60, 38))
    fd.text((60 + lc.width + 18, 52), meta["footer"], font=font(26), fill=MUTED + (255,))
    fs = font(24, True)
    txt = f"Scène {idx:02d} / {total:02d}"
    fd.text((W - 60 - fd.textlength(txt, font=fs), 52), txt, font=fs, fill=MUTED + (255,))
    foot_np = to_np(foot_img)

    # title overlay prebuilt (full frame, alpha will be scaled per frame)
    title_np = None
    if scene == "title":
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        y = int(H * 0.28)
        od.text((W // 2, y), meta["etab"], font=font(30), fill=ACCENT + (255,), anchor="mm")
        y += 48
        od.text((W // 2, y), meta["service"], font=font(24), fill=MUTED + (255,), anchor="mm")
        y += 100
        for ln in wrap(od, meta["title"], font(76, True), 1560):
            od.text((W // 2, y), ln, font=font(76, True), fill=(255, 255, 255, 255), anchor="mm")
            y += 92
        y += 26
        for ln in wrap(od, meta["subtitle"], font(34), 1400):
            od.text((W // 2, y), ln, font=font(34), fill=ACCENT2 + (255,), anchor="mm")
            y += 46
        y += 48
        ptxt = meta["patient"] + "  ·  Dossier commenté"
        pimg = make_chip(ptxt, font(30, True))
        ov.alpha_composite(pimg, (W // 2 - pimg.width // 2, y))
        title_np = to_np(ov)

    nb = len(bullets_np) if bullets_np else 0
    z0, z1 = 1.0, 1.12
    T_IN = 0.55

    for i in range(n):
        t = i / max(1, n - 1)
        ts = t * dur
        frame = buf.copy()

        if scene == "title":
            m = kb_contain(kb, ease(min(1, t / speak_frac)), 1.0, 1.14, W, H)
            frame = (0.40 * m.astype(np.float32) + 0.60 * frame).astype(np.uint8)
            a = min(1.0, ts / T_IN)
            blend_region(frame, title_np, 0, 0, gain=a)

        elif scene in ("split", "imaging", "steps"):
            if kb_list is not None:
                # per-step image swap with crossfade + local Ken Burns
                per = speak_frac / nb
                bi = min(nb - 1, int(t / per))
                local = (t - bi * per) / per
                mz0, mz1 = 1.03, 1.12
                cur = kb_contain(kb_list[bi], ease(local), mz0, mz1,
                                 bx[2] - bx[0], bx[3] - bx[1]).astype(np.float32)
                if bi > 0 and local < 0.14:
                    prev = kb_contain(kb_list[bi - 1], 1.0, mz0, mz1,
                                      bx[2] - bx[0], bx[3] - bx[1]).astype(np.float32)
                    a = local / 0.14
                    cur = prev * (1 - a) + cur * a
                paste_media(frame, cur.astype(np.uint8), media_mask, bx[0], bx[1])
            else:
                m = kb_contain(kb, ease(min(1, t / speak_frac)), z0, z1,
                               bx[2] - bx[0], bx[3] - bx[1])
                paste_media(frame, m, media_mask, bx[0], bx[1])
            if kb2 is not None and ix is not None:
                m2 = kb_contain(kb2, ease(min(1, t / speak_frac)), 1.0, 1.10,
                                ix[2] - ix[0], ix[3] - ix[1])
                mask2 = corner_mask(ix[2] - ix[0], ix[3] - ix[1], 12)
                paste_media(frame, m2, mask2, ix[0], ix[1])
            # bullets reveal (slide-in from right)
            per = speak_frac / nb
            yb = ty
            for bi, (bimg, bh) in enumerate(bullets_np):
                st = bi * per
                pr = float(np.clip((t - st) / max(0.12, per * 0.55), 0, 1))
                if pr <= 0:
                    break
                xo = int((1 - pr) * 46)
                blend_region(frame, bimg, cx0 + xo, yb, gain=pr)
                yb += bh

        elif scene == "timeline":
            liy = 640
            x0l, x1l = 140, W - 140
            a_line = min(1.0, ts / 0.5)
            cv2.line(frame, (x0l, liy), (x1l, liy), (int(90 * a_line),) * 3, 4)
            per = speak_frac / len(tl_items)
            for (ii, img_np, xx, byy, liy_, up, col) in tl_items:
                st = ii * per
                pr = float(np.clip((t - st) / max(0.15, per * 0.5), 0, 1))
                if pr <= 0:
                    break
                blend_region(frame, img_np, xx - img_np.shape[1] // 2, byy, gain=pr)
                if pr > 0.4:
                    if up:
                        cv2.line(frame, (xx, byy + img_np.shape[0]), (xx, liy), col, 2)
                    else:
                        cv2.line(frame, (xx, liy), (xx, byy), col, 2)

        # footer + progress bar
        blend_region(frame, foot_np, 0, H - 130)
        bar_y = H - 22
        frame[bar_y:bar_y + 8, :] = (frame[bar_y:bar_y + 8, :] * 0.35).astype(np.uint8) + np.array((30, 30, 30), np.uint8)
        wp = int(W * t)
        if wp > 0:
            frame[bar_y:bar_y + 8, :wp] = ACCENT
        xt = int(W * (idx - 1) / total)
        frame[bar_y - 6:bar_y + 14, xt:xt + 2] = (220, 230, 240)

        # fade in / out (seconds-based)
        alpha = 1.0
        if ts < T_IN:
            alpha = ts / T_IN
        if ts > dur - 0.6:
            alpha = min(alpha, max(0.0, (dur - ts) / 0.6))
        if alpha < 1.0:
            frame = (frame * alpha).astype(np.uint8)
        if OUT_SCALE < 0.999:
            frame = cv2.resize(frame, (int(W * OUT_SCALE), int(H * OUT_SCALE)),
                               interpolation=cv2.INTER_AREA)
        out.write(frame)
    return

def render_endcard(endcard, meta, dur, idx, fps, out):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.text((W // 2, int(H * 0.32)), endcard["title"], font=font(84, True),
           fill=(255, 255, 255, 255), anchor="mm")
    y = int(H * 0.47)
    for ln in endcard["lines"]:
        d.text((W // 2, y), ln, font=font(34), fill=ACCENT2 + (255,), anchor="mm")
        y += 52
    d.text((W // 2, int(H * 0.72)), meta["footer"], font=font(26), fill=MUTED + (255,), anchor="mm")
    lc = logo_chip(72)
    ov.alpha_composite(lc, (W // 2 - lc.width // 2, int(H * 0.78)))
    ov_np = to_np(ov)
    n = int(dur * fps)
    buf = np.array(BG.convert("RGB"))
    for i in range(n):
        t = i / max(1, n - 1)
        ts = t * dur
        frame = buf.copy()
        a = min(1.0, ts / 0.7)
        blend_region(frame, ov_np, 0, 0, gain=a)
        bar_y = H - 22
        frame[bar_y:bar_y + 8, :] = (frame[bar_y:bar_y + 8, :] * 0.35).astype(np.uint8) + np.array((30, 30, 30), np.uint8)
        frame[bar_y:bar_y + 8, :int(W * (0.95 + 0.05 * t))] = ACCENT
        alpha = 1.0 if ts < dur - 0.4 else max(0.0, (dur - ts) / 0.4)
        if alpha < 1.0:
            frame = (frame * alpha).astype(np.uint8)
        if OUT_SCALE < 0.999:
            frame = cv2.resize(frame, (int(W * OUT_SCALE), int(H * OUT_SCALE)),
                               interpolation=cv2.INTER_AREA)
        out.write(frame)

# ---------------------------------------------------------------- audio
def probe_dur(path):
    r = subprocess.run([FF, "-i", path], capture_output=True, text=True)
    for ln in r.stderr.splitlines():
        if "Duration:" in ln:
            part = ln.split("Duration:")[1].split(",")[0].strip()
            hh, mm, ss = part.split(":")
            return int(hh) * 3600 + int(mm) * 60 + float(ss)
    raise RuntimeError(f"no duration for {path}")

def decode_wav(path, sr=44100):
    r = subprocess.run([FF, "-i", path, "-ar", str(sr), "-ac", "1", "-f", "s16le", "-"],
                       capture_output=True)
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0

def make_music(total, sr=44100):
    chords = [(110.0, 164.81, 220.0, 329.63),
              (87.31, 130.81, 174.61, 261.63),
              (98.0, 146.83, 196.0, 293.66),
              (82.41, 123.47, 164.81, 246.94)]
    seg_len = 8.0
    n = int(total * sr)
    out = np.zeros(n, np.float32)
    nrep = int(math.ceil(total / (seg_len * len(chords))))
    for rep in range(nrep):
        for ci, ch in enumerate(chords):
            t0 = (rep * len(chords) + ci) * seg_len
            i0 = int(t0 * sr); i1 = min(n, int((t0 + seg_len) * sr))
            if i0 >= n:
                break
            m = np.arange(i1 - i0) / sr
            env = np.clip(np.minimum(m / 2.2, 1.0) * np.minimum((seg_len - m) / 2.2, 1.0), 0, 1)
            s = np.zeros(i1 - i0, np.float32)
            for f in ch:
                s += np.sin(2 * np.pi * f * m + ci).astype(np.float32)
                s += 0.35 * np.sin(2 * np.pi * f * 2.003 * m + ci).astype(np.float32)
            out[i0:i1] += env * s / len(ch)
    out /= (np.max(np.abs(out)) + 1e-9)
    g = 0.10
    fade = int(3 * sr)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return (out * g).astype(np.float32)

def build_audio(durs, segs, endcard_dur, sr=44100):
    total = sum(durs)
    buf = np.zeros(int((total + endcard_dur) * sr) + sr, np.float32)
    t = 0.0
    for seg, dur in zip(segs, durs):
        p = os.path.join(VID, f"narr_{seg['id']}.mp3")
        if os.path.exists(p):
            wv = decode_wav(p, sr)
            i0 = int(t * sr)
            end = min(len(buf), i0 + len(wv))
            buf[i0:end] += wv[:end - i0]
        t += dur
    mus = make_music(total + endcard_dur, sr)
    if len(mus) < len(buf):
        mus = np.pad(mus, (0, len(buf) - len(mus)))
    buf += mus[: len(buf)]
    peak = np.max(np.abs(buf)) or 1.0
    if peak > 0.95:
        buf *= 0.95 / peak
    apath = os.path.join(VID, "final", "audio_mix.wav")
    ww = wave.open(apath, "w")
    ww.setnchannels(1); ww.setsampwidth(2); ww.setframerate(sr)
    ww.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
    ww.close()
    return apath

# ---------------------------------------------------------------- srt
def fmt_srt(t):
    hh = int(t // 3600); mm = int((t % 3600) // 60); ss = int(t % 60); ms = int((t - int(t)) * 1000)
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"

def build_srt(segs, durs, path):
    t = 0.0; idx = 1; out = []
    for seg, dur in zip(segs, durs):
        speak = dur - PAD_END
        sents, cur = [], ""
        for w_ in seg["text"].split():
            cur = (cur + " " + w_).strip()
            if cur.endswith((".", ":", "!", "?")):
                sents.append(cur); cur = ""
        if cur:
            sents.append(cur)
        chars = sum(len(s) for s in sents) or 1
        t0 = t
        for s in sents:
            cd = speak * len(s) / chars
            out.append(f"{idx}\n{fmt_srt(t0)} --> {fmt_srt(t0 + cd)}\n{s.strip()}\n")
            t0 += cd; idx += 1
        t += dur
    open(path, "w", encoding="utf-8").write("\n".join(out))

# ---------------------------------------------------------------- main
def main():
    global BG, OUT_SCALE
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--range", default="1-end", help='ex: "1-5", "6-end", "1-end"')
    ap.add_argument("--prefix", default="final/VIDEO_CLINIQUE_CHONDROSARCOME")
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--audio-only", action="store_true")
    ap.add_argument("--mux", action="store_true")
    args = ap.parse_args()
    OUT_SCALE = args.scale

    os.makedirs(os.path.join(VID, "final"), exist_ok=True)
    data = json.load(open(os.path.join(VID, "narration.json"), encoding="utf-8"))
    segs = data["segments"]; meta = data["meta"]; endcard = data["endcard"]

    durs = []
    for s in segs:
        p = os.path.join(VID, f"narr_{s['id']}.mp3")
        if os.path.exists(p):
            durs.append(probe_dur(p) + PAD_END)
        elif args.allow_missing:
            print(f"!! missing {p} -> placeholder 14 s")
            durs.append(14.0)
        else:
            sys.exit(f"missing narration {p}")
    total = sum(durs)
    print(f"total duration ≈ {total/60:.1f} min", flush=True)

    if args.audio_only:
        apath = build_audio(durs, segs, 6.0)
        print("audio done:", apath)
        return

    if args.mux:
        # concat existing part files (prefix_*.mp4 except _AMMOUR_FARIDA) + audio
        import glob as g_
        parts = sorted(p for p in g_.glob(os.path.join(VID, args.prefix + "_part*.mp4")))
        if not parts:
            parts = sorted(p for p in g_.glob(os.path.join(VID, args.prefix + "_mute.mp4")))
            if len(parts) == 1:
                parts = []
        lst = os.path.join(VID, "final", "parts.txt")
        with open(lst, "w") as fh:
            for p in parts:
                fh.write(f"file '{p}'\n")
        out = os.path.join(VID, args.prefix + "_AMMOUR_FARIDA.mp4")
        if parts:
            vcmd = [FF, "-y", "-f", "concat", "-safe", "0", "-i", lst]
        else:
            vcmd = [FF, "-y", "-i", os.path.join(VID, args.prefix + "_mute.mp4")]
        apath = os.path.join(VID, "final", "audio_mix.wav")
        subprocess.run(vcmd + ["-i", apath, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                               "-shortest", "-movflags", "+faststart", out],
                       check=True, capture_output=True)
        build_srt(segs, durs, os.path.join(VID, "final", "SOUS_TITRES.srt"))
        print("DONE:", out)
        return

    BG = make_background()

    a, b = args.range.split("-")
    start = int(a)
    end = len(segs) + 1 if b == "end" else int(b)  # scene numbers 1..n ; n+1 = endcard
    vpath = os.path.join(VID, args.prefix + ("" if args.range == "1-end" else f"_part{start}") + "_mute.mp4")
    OW, OH = int(W * OUT_SCALE), int(H * OUT_SCALE)
    cmd = [FF, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}",
           "-r", str(args.fps), "-i", "-", "-an", "-c:v", "libx264", "-preset", "faster",
           "-crf", "20", "-pix_fmt", "yuv420p", vpath]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    endcard_dur = 6.0
    for i, (seg, dur) in enumerate(zip(segs, durs), 1):
        if i < start:
            continue
        if i > end:
            break
        print(f"scene {i}/{len(segs)} {seg['id']} dur={dur:.1f}s", flush=True)
        render_scene(seg, meta, dur, i, len(segs) + 1, args.fps, proc.stdin)
    if end == len(segs) + 1:
        print("endcard", flush=True)
        render_endcard(endcard, meta, endcard_dur, len(segs) + 1, args.fps, proc.stdin)
    proc.stdin.close(); proc.wait()
    print("video part done:", vpath)

if __name__ == "__main__":
    main()
