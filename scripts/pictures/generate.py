"""Make study pictures on this computer with stable-diffusion.cpp and Z-Image-Turbo.

    python scripts/pictures/generate.py LIST.tsv WORKDIR --tools DIR [--only 水,茶] [--seed N]

LIST.tsv: hanzi, kind (object / scene / abstract), scene, separated by tabs, and if need be
the pinyin (a word with two readings has a picture for each).
DIR holds sd/ (stable-diffusion.cpp) and models/ (see docs/pictures.md).
Pictures already in WORKDIR are left alone, so a stopped run carries on where it was;
--only makes the named words again.
"""
import argparse, ctypes, hashlib, json, subprocess, sys, time
from pathlib import Path

STYLE = (
    "Simple flat vector-style illustration with soft warm colours, clean dark outlines, "
    "the subject drawn large so that it fills most of the frame, plain pale cream background, uncluttered, "
    "no writing anywhere. The picture shows: "
)


def rows(path):
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            hanzi, kind, scene, *pinyin = line.split("\t")
            yield hanzi, kind, scene, "".join(pinyin)


def name(hanzi, pinyin=""):
    return hashlib.sha256((hanzi + pinyin).encode()).hexdigest()[:16]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("list")
    a.add_argument("work", type=Path)
    a.add_argument("--tools", type=Path, required=True)
    a.add_argument("--only", default="")
    a.add_argument("--seed", type=int, default=42)
    a.add_argument("--size", type=int, default=768)
    a.add_argument("--limit", type=int, default=0)
    a = a.parse_args()
    a.work.mkdir(parents=True, exist_ok=True)
    only = set(filter(None, a.only.split(",")))
    exe = next(p for n in ("sd-cli.exe", "sd.exe", "sd-cli", "sd") for p in a.tools.glob(f"sd/**/{n}"))
    models = a.tools / "models"
    sys.stdout.reconfigure(encoding="utf-8")  # Windows writes logs in a code page without hanzi
    sys.stderr.reconfigure(encoding="utf-8")
    if sys.platform == "win32":  # no sleeping while this runs (the screen still may)
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    made, failed = 0, []
    for hanzi, _, scene, pinyin in rows(a.list):
        out = a.work / f"{name(hanzi, pinyin)}.png"
        if (only and hanzi not in only) or (not only and out.exists()):
            continue
        if a.limit and made >= a.limit:
            break
        t = time.time()
        part = a.work / "part.png"
        part.unlink(missing_ok=True)
        r = subprocess.run(
            [exe, "--diffusion-model", models / "z_image_turbo-Q5_0.gguf", "--llm", models / "Qwen3-4B-Q4_K_M.gguf",
             "--vae", models / "ae.safetensors", "-p", STYLE + scene + ".", "--cfg-scale", "1.0", "--steps", "8",
             "-W", str(a.size), "-H", str(a.size), "--seed", str(a.seed), "--diffusion-fa", "--offload-to-cpu",
             "-o", part],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode or not part.exists():
            failed.append(hanzi)
            print(f"{hanzi}: failed\n{(r.stdout + r.stderr)[-1500:]}", flush=True)
            if len(failed) > 20:
                raise SystemExit("Too many failures: stopping.")
            time.sleep(10)
            continue
        part.replace(out)
        made += 1
        print(json.dumps({"word": hanzi, "seconds": round(time.time() - t, 1)}, ensure_ascii=False), flush=True)
    if failed:
        raise SystemExit(f"Not made (run again): {','.join(failed)}")


if __name__ == "__main__":
    main()
