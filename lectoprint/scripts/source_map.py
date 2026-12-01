import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

import numpy as np
import pdfplumber
from PIL import Image

LOW_TEXT = 350
MIN_IMG_FRAC = 0.02
MIN_VEC = 6
MIN_PIXELS = 1.5
CROP_DPI = 200


def _box(o):
    return (round(o["x0"]), round(o["top"]), round(o["x1"]), round(o["bottom"]))


def _sig(o):
    return (o["object_type"],) + _box(o)


def _pixels(path, pdf, dpi=24):
    tmp = tempfile.mkdtemp()
    try:
        subprocess.run(["pdftoppm", "-gray", "-r", str(dpi), path, os.path.join(tmp, "p")], check=True)
        arr = [np.asarray(Image.open(f), dtype=np.int16) for f in sorted(glob.glob(os.path.join(tmp, "p-*.pgm")))]
    finally:
        shutil.rmtree(tmp)
    h = min(a.shape[0] for a in arr); w = min(a.shape[1] for a in arr)
    arr = np.stack([a[:h, :w] for a in arr])
    med = np.median(arr, axis=0)
    s = dpi / 72.0
    out = []
    for a, p in zip(arr, pdf.pages):
        diff = np.abs(a - med) > 40
        mask = np.zeros_like(diff)
        for wd in p.extract_words():
            x0, y0, x1, y1 = [int(v * s) for v in (wd["x0"] - 2, wd["top"] - 2, wd["x1"] + 2, wd["bottom"] + 2)]
            mask[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = True
        out.append(round(float((diff & ~mask).mean()) * 100, 1))
    return out


def _union(boxes):
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def analyse(path):
    pages = []
    with pdfplumber.open(path) as pdf:
        n = len(pdf.pages)
        img_count, obj_count = Counter(), Counter()
        raw = []
        for p in pdf.pages:
            imgs = [_box(i) for i in p.images]
            objs = [_sig(o) for o in p.rects + p.lines + p.curves]
            img_count.update(set(imgs)); obj_count.update(set(objs))
            raw.append((p, imgs, objs))
        px = _pixels(path, pdf)
        tmpl = max(2, int(n * 0.3))
        for k, (p, imgs, objs) in enumerate(raw, 1):
            area = float(p.width * p.height)
            chars = len((p.extract_text() or "").strip())
            own_imgs = [b for b in imgs if img_count[b] < tmpl and (b[2] - b[0]) * (b[3] - b[1]) / area >= MIN_IMG_FRAC]
            own_vec = [o for o in objs if obj_count[o] < tmpl]
            reasons = []
            if own_imgs:
                reasons.append("image")
            if len(own_vec) >= MIN_VEC:
                reasons.append("drawing")
            if px[k - 1] >= MIN_PIXELS:
                reasons.append("visual content")
            if chars < LOW_TEXT and k not in (1, n):
                reasons.append("little text")
            crops = []
            sc = CROP_DPI / 72.0
            body = [o[1:] for o in own_vec if o[2] > p.height * 0.14]
            for b in own_imgs + ([_union(body)] if len(body) >= MIN_VEC else []):
                x0, y0, x1, y1 = [max(0, v) for v in (b[0] - 6, b[1] - 6, b[2] + 6, b[3] + 6)]
                crops.append("-x %d -y %d -W %d -H %d" % (x0 * sc, y0 * sc, (x1 - x0) * sc, (y1 - y0) * sc))
            pages.append(dict(page=k, chars=chars, images=len(own_imgs), vector_objects=len(own_vec), visual_pct=px[k - 1],
                              open_as_image=bool(reasons), reasons=reasons, crop_hints=crops))
    return pages


def overview(path, out_dir, per_sheet=12, cols=4, dpi=22):
    tmp = tempfile.mkdtemp()
    try:
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), path, os.path.join(tmp, "t")], check=True)
        files = sorted(glob.glob(os.path.join(tmp, "t-*.png")))
        sheets = []
        for s in range(0, len(files), per_sheet):
            ims = [Image.open(f) for f in files[s:s + per_sheet]]
            w, h = ims[0].size
            rows = (len(ims) + cols - 1) // cols
            sheet = Image.new("RGB", (w * cols, h * rows), "white")
            for i, im in enumerate(ims):
                sheet.paste(im, ((i % cols) * w, (i // cols) * h))
            name = os.path.join(out_dir, "overview_%02d.png" % (s // per_sheet + 1))
            sheet.save(name); sheets.append(name)
    finally:
        shutil.rmtree(tmp)
    return sheets


def main():
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "source_map"
    os.makedirs(out, exist_ok=True)
    subprocess.run(["pdftotext", "-layout", src, os.path.join(out, "text.txt")], check=True)
    pages = analyse(src)
    sheets = overview(src, out)
    flagged = [p["page"] for p in pages if p["open_as_image"]]
    with open(os.path.join(out, "pages.json"), "w") as f:
        json.dump(dict(source=src, pages=pages, open_as_image=flagged, overview=sheets), f, indent=1)
    print("pages: %d, text: %s" % (len(pages), os.path.join(out, "text.txt")))
    print("open as image (%d): %s" % (len(flagged), ", ".join(map(str, flagged)) or "none"))
    for p in pages:
        if p["open_as_image"]:
            hint = ("; crop at %d dpi: %s" % (CROP_DPI, " | ".join(p["crop_hints"]))) if p["crop_hints"] else ""
            print("  p.%d: %s%s" % (p["page"], ", ".join(p["reasons"]), hint))
    print("overview sheets: %s" % " ".join(sheets))


if __name__ == "__main__":
    main()
