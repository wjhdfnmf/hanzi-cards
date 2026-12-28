# Plan: making the pictures with Google instead

Status: a plan. Nothing here has been run or paid for. Prices and limits were read on 28 December
2026 from Google's own pages (links at the end); check them again before paying.

## When to choose this

The pilot made pictures on this computer in 9.6 seconds each, for nothing: about 7 hours for HSK 1–4 and 32
for every word. Google's batch service makes them elsewhere for about 1.7 US cents each. The pilot's
pictures were good, so local generation is the default; choose Google if its pictures turn out clearly
better on hard scenes (people, hands, abstract words) or the graphics card can't be spared. Both ways end in the same pack
([pictures.md](pictures.md)), so the app needs no change and the two can be mixed.

## Model and cost

**`gemini-3.1-flash-lite-image`, batch, 1K (1024 px)**: $0.0168 a picture, half the normal price. 1K is
its only size and is more than enough: packs hold 512 px.

| | Words | Pictures | With 15% made twice |
|---|---|---|---|
| Trial (the pilot's 100 words) | 100 | $1.68 | $1.93 |
| HSK 1–4 | about 2,620 | $44 | $51 |
| Every word | 12,012 | $202 | $232 |

- Prompts are charged too, at $0.125 per million tokens: about 15 cents for all 12,012 at 100 tokens each.
- 15% is close to the pilot, where 17 pictures were made again for 100 words. The trial gives Google's own figure.
- `gemini-nano-banana-2.1` costs the same in batch at 1K and accepts up to 14 reference pictures, so it is
  the one to try if the style drifts from picture to picture. Run the trial on both ($3.36).
- There is no free tier for making pictures.

## What it needs from you

1. A Google AI Studio account with billing. The first paid tier usually asks for $5 up front.
2. An API key, set by you as `GEMINI_API_KEY` in the terminal that runs the script. It is never written
   to a file, the repository or the app.
3. A spending limit on the account, set before the first run.

## Steps

1. **Scenes.** Each word needs a one-line scene, as in `scripts/pictures/pilot.tsv`. The pilot's were
   written by hand by Claude. For thousands, a language model writes them from the word, pinyin and
   meaning, and also sorts each word into object / scene / abstract. This step is needed for local
   generation too and isn't priced here. Read through a sample of 100 before going on.
2. **Script** (`scripts/pictures/google.py`, to be written), reading the same list as `generate.py`:
   - `prepare` writes the JSONL, one line a word:
     `{"key": "<id>", "request": {"contents": [...], "generation_config": {"responseModalities": ["TEXT", "IMAGE"]}}}`
   - `submit` uploads a file and starts the job. It prints the number of pictures and the cost, and
     goes on only when told `--yes`.
   - `fetch` saves finished pictures under the names `generate.py` uses, and lists what failed.
   - The job's id is saved, so nothing is submitted, or paid for, twice.
3. **Trial** with the pilot's 100 words, set side by side with the local ones. Decide here.
4. **HSK 1–4**, in batches of about 1,000 pictures. The first paid tier allows 2 million queued tokens and
   a picture is 1,120, so if pictures count towards that, one batch of 1,000 fits at a time.
5. **Check** the contact sheets that `pack.py` makes. Wrong or unclear pictures get a new scene and go
   in the next batch.
6. **Pack** with `pack.py`, and add it in Settings › Studying.
7. **HSK 5–9 and your own decks**, only if HSK 1–4 proved useful.

Google aims to finish a batch within 24 hours. A job still waiting after 48 hours
expires without results. Allow about 3 days for HSK 1–4 and up to 2 weeks for everything on the first
tier. The second tier ($100 prepaid in total) queues far more at once.

## Rights and privacy

- **What is sent:** the scene descriptions only. No cards, progress or anything about you. On the paid
  tier Google says it doesn't use prompts or results to improve its products; it keeps logs for a
  limited time to police misuse.
- **Ownership:** Google claims none over the pictures. Its terms don't say outright whether they may be
  shipped inside an app, and leave responsibility for sharing them with you.
- **Watermark:** every picture carries an invisible SynthID mark and C2PA data saying it is AI-made.
  Converting to WebP drops the C2PA data. SynthID is designed to survive.
- **Two terms to read before relying on this:** the API is offered for professional or business use rather
  than consumer use, and not for services directed at under-18s.
- **If a pack is offered to everyone,** say in the README and PRIVACY.md where it is downloaded from and
  that the pictures are AI-made.

## Not confirmed

To settle during the trial: how a square shape is asked for in a batch request (the prompt will also
ask for one), the file type that comes back, how long results can be fetched, and whether failed
requests are charged.

## Sources

[Prices](https://aistudio.google.com/docs/pricing) ·
[Batch API](https://aistudio.google.com/docs/batch-api) ·
[Limits](https://aistudio.google.com/docs/rate-limits) ·
[Terms](https://aistudio.google.com/docs/terms) ·
[The model](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite-image)
