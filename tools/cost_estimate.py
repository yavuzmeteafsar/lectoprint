import argparse
import glob
import json
import math
import os
import subprocess
import sys
import tempfile

CHARS_PER_TOKEN = 3.6
MAX_EDGE = 1568
MAX_PIXELS = 1.15e6
A4 = (595, 842)


def text_tokens(s):
    return int(math.ceil(len(s) / CHARS_PER_TOKEN))


def file_tokens(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return text_tokens(f.read())


def image_tokens(w, h):
    s = min(1.0, MAX_EDGE / float(max(w, h)))
    w, h = w * s, h * s
    if w * h > MAX_PIXELS:
        s = math.sqrt(MAX_PIXELS / (w * h)); w, h = w * s, h * s
    return int(math.ceil(w * h / 750.0))


def page_px(size_pt, dpi):
    return size_pt[0] * dpi / 72.0, size_pt[1] * dpi / 72.0


def sheet_tokens(n_pages, size_pt, dpi, per_sheet, cols):
    w, h = page_px(size_pt, dpi)
    total = 0
    for s in range(0, n_pages, per_sheet):
        k = min(per_sheet, n_pages - s)
        rows = int(math.ceil(k / float(cols)))
        total += image_tokens(w * min(cols, k), h * rows)
    return total


def pdf_pages(path):
    out = subprocess.run(["pdfinfo", path], capture_output=True, text=True, check=True).stdout
    n = int(next(l for l in out.splitlines() if l.startswith("Pages:")).split()[1])
    size = next(l for l in out.splitlines() if l.startswith("Page size:")).split()
    return n, (float(size[2]), float(size[4]))


def page_text_tokens(path, n):
    toks = []
    for k in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-layout", "-f", str(k), "-l", str(k), path, "-"], capture_output=True, text=True).stdout
        toks.append(text_tokens(t))
    return toks


def source_map(skill, source):
    tmp = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(skill, "scripts", "source_map.py"), source, tmp], capture_output=True, check=True)
    with open(os.path.join(tmp, "pages.json")) as f:
        data = json.load(f)
    return data, tmp


def crop_tokens(hint):
    v = dict(zip(hint.split()[0::2], hint.split()[1::2]))
    return image_tokens(float(v["-W"]), float(v["-H"]))


def estimate(skill, source, output, build_dir, figure_pages, crops, close_fallback=None):
    text_first = os.path.exists(os.path.join(skill, "scripts", "source_map.py"))
    n_src, size_src = pdf_pages(source)
    page_img = image_tokens(*page_px(size_src, 150))
    per_page_text = page_text_tokens(source, n_src)
    r = {}
    r["SKILL.md read"] = file_tokens(os.path.join(skill, "SKILL.md"))
    if text_first:
        data, tmp = source_map(skill, source)
        flagged = data["open_as_image"]
        from PIL import Image
        sheets = sum(image_tokens(*Image.open(p).size) for p in data["overview"])
        r["source: text"] = file_tokens(os.path.join(tmp, "text.txt"))
        r["source: pages opened as images"] = len(flagged) * image_tokens(*page_px(size_src, 100))
        r["source: overview sheets"] = sheets
        hints = {p["page"]: p["crop_hints"] for p in data["pages"]}
        r["figures: locate renders"] = sum(image_tokens(*page_px(size_src, 72)) for k in figure_pages if not hints.get(k))
        r["figures: crop checks"] = crops
        missed = sorted(set(figure_pages) - set(flagged))
        r["_unflagged_text_risk"] = [q["page"] for q in data["pages"] if (q.get("scripts") or "garbled text" in q["reasons"]) and not q["open_as_image"]]
        r["_emphasis"] = sum(q.get("emphasis", 0) for q in data["pages"])
        r["_worst_reading"] = r["source: text"] + n_src * image_tokens(*page_px(size_src, 100))
        r["_flagged"] = len(flagged)
    else:
        r["source: text"] = sum(per_page_text)
        r["source: pages opened as images"] = n_src * page_img
        r["source: overview sheets"] = 0
        r["figures: locate renders"] = len(figure_pages) * image_tokens(*page_px(size_src, 72))
        r["figures: crop checks"] = crops
        missed = []
    n_out, size_out = pdf_pages(output)
    log = os.path.splitext(output)[0] + ".pages.json"
    close = json.load(open(log))["check_closely"] if os.path.exists(log) else None
    builder = open(os.path.join(skill, "scripts", "doc_builder.py")).read()
    targeted = "check_closely" in builder
    n_close = len(close) if close is not None else (close_fallback if close_fallback is not None else max(1, n_out // 3))
    if targeted:
        r["preview: overview sheets"] = sheet_tokens(n_out, size_out, 40, 12, 4)
    else:
        r["preview: overview sheets"] = sheet_tokens(n_out, size_out, 60, 6, 3)
    r["preview: close-up pages"] = n_close * image_tokens(*page_px(size_out, 110))
    if build_dir:
        r["output: build files written"] = sum(file_tokens(p) for p in glob.glob(os.path.join(build_dir, "*.py")) if not p.endswith("doc_builder.py"))
    return r, missed


def main():
    ap = argparse.ArgumentParser(description="Estimate the token cost of one Lectoprint run for two skill versions. "
                                 "Text: %.1f characters per token. Images: scaled to %d px on the long edge and %.2f MP, then w*h/750. "
                                 "These are estimates for comparison, not billing." % (CHARS_PER_TOKEN, MAX_EDGE, MAX_PIXELS / 1e6))
    ap.add_argument("--base", required=True, help="skill folder of the reference version")
    ap.add_argument("--new", required=True, help="skill folder of the version under test")
    ap.add_argument("--source", required=True, help="source slides (PDF)")
    ap.add_argument("--figures", required=True, help="comma-separated source pages that hold figures (hand-labelled)")
    ap.add_argument("--base-output", required=True); ap.add_argument("--new-output", required=True)
    ap.add_argument("--base-build"); ap.add_argument("--new-build")
    a = ap.parse_args()
    figs = [int(x) for x in a.figures.split(",") if x.strip()]
    crops = 0
    _, size_src = pdf_pages(a.source)
    hints = {}
    for skill in (a.new, a.base):
        if os.path.exists(os.path.join(skill, "scripts", "source_map.py")):
            hints = {p["page"]: p["crop_hints"] for p in source_map(skill, a.source)[0]["pages"]}
            break
    for k in figs:
        crops += sum(crop_tokens(h) for h in hints[k]) if hints.get(k) else image_tokens(*page_px(size_src, 200))
    logs = [os.path.splitext(o)[0] + ".pages.json" for o in (a.new_output, a.base_output)]
    close_fallback = next((len(json.load(open(l))["check_closely"]) for l in logs if os.path.exists(l)), None)
    rb, _ = estimate(a.base, a.source, a.base_output, a.base_build, figs, crops, close_fallback)
    rn, missed = estimate(a.new, a.source, a.new_output, a.new_build, figs, crops, close_fallback)
    extra = {k: rn.pop(k) for k in list(rn) if k.startswith("_")}
    keys = list(dict.fromkeys(list(rb) + list(rn)))
    print("%-34s %10s %10s %8s" % ("stage", "base", "new", "change"))
    for k in keys:
        b, n = rb.get(k, 0), rn.get(k, 0)
        print("%-34s %10d %10d %8s" % (k, b, n, ("%+.0f%%" % ((n - b) * 100.0 / b)) if b else "-"))
    tb, tn = sum(rb.values()), sum(rn.values())
    print("%-34s %10d %10d %+7.0f%%" % ("TOTAL", tb, tn, (tn - tb) * 100.0 / tb))
    print("figure pages missed by the new version: %s" % (", ".join(map(str, missed)) or "none"))
    fail = bool(missed) or tn > tb
    if extra:
        risk = extra["_unflagged_text_risk"]
        print("pages opened as images: %d; emphasised words marked in text: %d" % (extra["_flagged"], extra["_emphasis"]))
        print("pages with sub/superscripts or garbled text not opened as images: %s" % (", ".join(map(str, risk)) or "none"))
        base_read = rb["source: text"] + rb["source: pages opened as images"]
        worst = tn - (rn["source: text"] + rn["source: pages opened as images"] + rn["source: overview sheets"]) + extra["_worst_reading"]
        print("worst case (every page opened as an image): reading %d vs base %d; total %d vs base %d (%+.0f%%)"
              % (extra["_worst_reading"], base_read, worst, tb, (worst - tb) * 100.0 / tb))
        fail = fail or bool(risk) or worst > tb
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
