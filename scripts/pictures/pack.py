"""Turn generated pictures into a pack the app can add (Settings › Studying › Picture pack).

    python scripts/pictures/pack.py LIST.tsv WORKDIR CARDS.db OUT.zip [--skip 都,也]

CARDS.db: a COPY of hanzi-cards.db (never the live file), for each word's pinyin.
Needs Pillow. Also writes WORKDIR/sheet-N.jpg, contact sheets for checking the pictures.
"""
import argparse, hashlib, io, json, sqlite3, sys, zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from generate import name, rows

SIZE = 512


def sheets(work, items):
    font = ImageFont.truetype("msyh.ttc", 26)
    for n in range(0, len(items), 20):
        sheet = Image.new("RGB", (5 * 300, 4 * 340), "white")
        draw = ImageDraw.Draw(sheet)
        for i, (hanzi, png) in enumerate(items[n:n + 20]):
            x, y = i % 5 * 300, i // 5 * 340
            sheet.paste(Image.open(png).convert("RGB").resize((296, 296)), (x + 2, y))
            draw.text((x + 8, y + 298), hanzi, "black", font)
        sheet.save(work / f"sheet-{n // 20 + 1}.jpg", quality=85)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("list")
    a.add_argument("work", type=Path)
    a.add_argument("cards", type=Path)
    a.add_argument("out", type=Path)
    a.add_argument("--skip", default="")
    a = a.parse_args()
    skip = set(filter(None, a.skip.split(",")))
    db = sqlite3.connect(f"{a.cards.resolve().as_uri()}?mode=ro", uri=True)
    pictures, files, shown = [], {}, []
    for hanzi, kind, _, pinyin in rows(a.list):
        png = a.work / f"{name(hanzi, pinyin)}.png"
        if not png.exists():
            print("no picture yet:", hanzi)
            continue
        shown.append((hanzi, png))
        if hanzi in skip:
            continue
        readings = [pinyin] if pinyin else [r[0] for r in db.execute("SELECT DISTINCT pinyin FROM cards WHERE hanzi = ?", (hanzi,))]
        if len(readings) != 1:
            print("left out (needs one reading):", hanzi, readings)
            continue
        buf = io.BytesIO()
        Image.open(png).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS).save(buf, "WEBP", quality=80, method=6)
        file = hashlib.sha256(buf.getvalue()).hexdigest()[:16] + ".webp"
        files[file] = buf.getvalue()
        pictures.append({"hanzi": hanzi, "pinyin": readings[0], "file": file, "kind": kind})
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(a.out, "w") as z:
        z.writestr("index.json", json.dumps({"format": 1, "pictures": pictures}, ensure_ascii=False))
        for file, data in files.items():
            z.writestr(file, data)
    sheets(a.work, shown)
    print(f"{len(pictures)} pictures, {a.out.stat().st_size / 1e6:.1f} MB -> {a.out}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
