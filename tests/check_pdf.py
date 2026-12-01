import re
import subprocess
import sys

ASCII_TR = ["Donusum", "donusum", "Adim", "adim", "icin", "cunku", "Sinav", "sinav", "Ozet", "ozet", "Tanim", "tanim", "Dogru", "Yanlis", "degil"]
EN_WORDS = ["the", "and", "which", "state", "states", "string", "answer", "true", "false", "subset", "closure"]


def run(*a):
    return subprocess.run(a, capture_output=True, text=True, check=True).stdout


def check(path, lang, checks=None):
    errors = []
    fonts = run("pdffonts", path).splitlines()[2:]
    for line in fonts:
        cols = line.split()
        name = cols[0]
        if "DejaVu" not in name and not name.startswith("["):
            errors.append("non-DejaVu font: %s" % name)
        if "no" in cols[-5:-3]:
            errors.append("font not embedded: %s" % name)
    text = run("pdftotext", "-layout", path, "-")
    if not text.strip():
        errors.append("no text extracted")
    for mark, why in (("**", "source-map emphasis marker"), ("^{", "source-map superscript marker"), ("_{", "source-map subscript marker")):
        if mark in text:
            errors.append("%s left in the PDF: %r" % (why, mark))
    if lang in ("hybrid", "tr"):
        for w in ASCII_TR:
            if re.search(r"\b%s\b" % w, text):
                errors.append("ASCII-flattened Turkish word: %s" % w)
    if lang == "tr":
        body = re.sub(r"\([^)]*\)", " ", text)
        for w in EN_WORDS:
            if re.search(r"\b%s\b" % w, body, re.IGNORECASE):
                errors.append("English word outside parentheses in tr mode: %s" % w)
    if checks is not None:
        title, answers = ("Check Yourself", "Answers") if lang == "en" else ("Kendini Test Et", "Cevaplar")
        n_t = len(re.findall(r"^\s*%s" % title, text, re.M))
        n_a = len(re.findall(r"^\s*%s\s*$" % answers, text, re.M))
        if n_t != checks:
            errors.append("expected %d Check Yourself blocks, found %d" % (checks, n_t))
        if n_a != n_t:
            errors.append("Check Yourself blocks without an Answers block: %d blocks, %d answer blocks" % (n_t, n_a))
    pages = int(re.search(r"Pages:\s+(\d+)", run("pdfinfo", path)).group(1))
    return pages, errors


if __name__ == "__main__":
    failed = False
    for arg in sys.argv[1:]:
        parts = arg.split(":")
        path, lang = parts[0], parts[1]
        pages, errors = check(path, lang, int(parts[2]) if len(parts) > 2 else None)
        print("%s [%s] %d pages: %s" % (path, lang, pages, "OK" if not errors else "FAIL"))
        for e in errors:
            print("   - " + e)
        failed |= bool(errors)
    sys.exit(1 if failed else 0)
