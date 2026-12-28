# Pictures for the cards

Settings › Studying › **Pictures** shows a word's picture with its answer, in every study direction.
It is off until a **picture pack** is added there (adding the first one turns it on). Pictures are
never shown with the question. The pack made so far has 2,641 pictures: HSK 1–4 and other words.

## Packs

A pack is a `.zip` with one WebP file per picture (512 × 512) and `index.json`:

```json
{ "format": 1, "pictures": [
  { "hanzi": "水", "pinyin": "shuǐ", "file": "0123456789abcdef.webp", "kind": "object" }
] }
```

- `file`: the first 16 hex digits of the file's SHA-256, and `.webp`. No other names are accepted.
- `kind`: `object` (shows the word plainly), `scene`, or `abstract` (a memory aid). Kept for a later
  "picture → Chinese" direction, which should use only the plain ones.
- A picture belongs to a word, its characters and pinyin, so copies of a card share it, and 只 zhī and
  只 zhǐ can differ. If a card's pinyin is changed to another reading, the picture no longer matches.

Packs unpack into `pictures/` in the app-data folder, outside the cards database: backups and LINK
don't carry them, so each device adds the pack itself. A second pack adds to the first.

## Making a pack on this computer

Needs an NVIDIA card with 8 GB, Python with Pillow, and a folder (`TOOLS` below) holding:

- `sd/`: [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) (MIT), CUDA build
- `models/`: `z_image_turbo-Q5_0.gguf` ([Z-Image-Turbo](https://huggingface.co/leejet/Z-Image-Turbo-GGUF),
  Apache-2.0), `Qwen3-4B-Q4_K_M.gguf` ([Qwen](https://huggingface.co/Qwen/Qwen3-4B-GGUF), Apache-2.0) and
  `ae.safetensors` ([Comfy-Org](https://huggingface.co/Comfy-Org/z_image_turbo))

```
python scripts/pictures/counts.py scripts/pictures/hsk1-4.tsv WORK
python scripts/pictures/generate.py scripts/pictures/hsk1-4.tsv WORK --tools TOOLS
python scripts/pictures/pack.py scripts/pictures/hsk1-4.tsv WORK COPY-OF-hanzi-cards.db hsk1-4.zip
```

Lists have a word, its kind, a scene and (if need be) its pinyin on each line. `pilot.tsv` is the 100
pilot words; `hsk1-4.tsv` is the other 2,546, so one pack of both needs both lists joined and made into
one WORK. `counts.py` draws the pictures that must be exact (numbers, weekdays, days and years from today,
clock times, compass points): run it first, and `generate.py` leaves those alone. `generate.py` carries on
where it stopped; `--only 水,茶 --seed 7` makes those words again. `pack.py` also draws contact sheets for checking, and
`--skip` leaves words out. Give it a copy of the cards database, never the live file.

For making them with Google instead, see [google-pictures-plan.md](google-pictures-plan.md).

## What the pilot showed (28 December 2026, RTX 3070 8 GB)

- 100 pictures at 768 px took 9.6 seconds each, and the pack is 0.7 MB. At that rate HSK 1–4 (about
  2,620 words) is 7 hours and 20 MB, and every word (12,012) is 32 hours and 85 MB.
- 86 were kept as first made. 14 were made again with a new scene, and 3 of those a second time.
- Usual faults: people with no face, hands doing the wrong thing, stray shapes. Naming the face ("a smiling
  person with short hair") helps, and so do scenes without hand gestures. Every picture needs looking at.

## HSK 1–4 (28 December 2026)

- 2,546 pictures at about 9 seconds each, 6½ hours. The pack with the pilot's words is 20.7 MB.
- 335 (13%) were rejected on checking: usually the part that carries the meaning was missing or reversed.
  23 of those are now drawn by `counts.py`; the others were made again from new scenes, 27 of them twice or more.
- Asking for "a red cross" gives a medical cross (say "a red X mark"), and arrows point anywhere.
- Left out, as no picture helped: 之, 此次, 其次, 期, 的话 (`--skip`). Other grammar words are loose memory aids.
