#!/usr/bin/env python3
"""Convert OpenSLR SLR80 (Burmese, CC BY-SA 4.0) to MyanVoice manifests.

SLR80 layout (verified 2026-12-21, https://www.openslr.org/80):
  my_mm_female.zip (948,181,015 bytes) -> wave files + line_index.tsv
  (anonymized FileID <TAB> transcription). Only female recordings are
  released. Filenames look like bur_<speaker>_<id>.wav, so the speaker
  id is recoverable for a speaker-disjoint train/val split.

Output: train.jsonl / val.jsonl in the project manifest format:
  {"audio", "text" (voice text), "screen_text", "duration",
   "speaker", "source": "openslr-slr80", optional "ref_audio"}

Voice text goes through myanvoice.normalize so numbers/labels are spoken
as Burmese words; screen_text keeps the original transcript. Clips are
filtered on duration, clipping, near-silence and leftover digits in the
voice text. Audio itself is never committed (data/raw/ is gitignored);
attribution/share-alike duties are documented in docs/TRAINING.md.
"""

from __future__ import annotations

import argparse
import array
import hashlib
import json
import math
import random
import re
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from myanvoice.normalize import normalize  # noqa: E402

SPEAKER_RE = re.compile(r"^bur_(\d+)_")
DIGIT_RE = re.compile(r"[0-9၀-၉]")


def speaker_of(filename: str) -> str:
    m = SPEAKER_RE.match(Path(filename).name)
    return m.group(1) if m else "unknown"


def wav_stats(path: Path) -> dict:
    """Duration, sample rate, peak, RMS and near-silence ratio (16-bit PCM)."""
    with wave.open(str(path), "rb") as w:
        rate, n, ch, width = (w.getframerate(), w.getnframes(),
                              w.getnchannels(), w.getsampwidth())
        frames = w.readframes(n)
    stats = {"duration": n / rate if rate else 0.0, "sample_rate": rate,
             "channels": ch, "peak": 0.0, "rms": 0.0, "silence_ratio": 1.0}
    if width == 2 and frames:
        samples = array.array("h")
        samples.frombytes(frames[: len(frames) - len(frames) % 2])
        if ch > 1:
            samples = samples[::ch]
        if samples:
            peak = max(abs(s) for s in samples) / 32768.0
            rms = math.sqrt(sum(s * s for s in samples) / len(samples)) / 32768.0
            quiet = sum(1 for s in samples if abs(s) < 328)  # < -40 dBFS
            stats.update(peak=peak, rms=rms,
                         silence_ratio=quiet / len(samples))
    return stats


def find_index(data_dir: Path) -> Path:
    candidates = sorted(data_dir.rglob("line_index*.tsv"))
    if not candidates:
        raise SystemExit(f"no line_index*.tsv under {data_dir}")
    return candidates[0]


def load_rows(data_dir: Path, min_dur: float, max_dur: float) -> tuple[list, dict]:
    index = find_index(data_dir)
    wav_by_name = {p.name: p for p in data_dir.rglob("*.wav")}
    rows, skipped = [], {"missing": 0, "duration": 0, "clipping": 0,
                         "silence": 0, "digits": 0, "empty": 0}
    for line in index.read_text(encoding="utf-8").splitlines():
        if not line.strip() or "\t" not in line:
            continue
        file_id, text = line.split("\t", 1)
        text = text.strip()
        name = file_id.strip()
        if not name.endswith(".wav"):
            name += ".wav"
        path = wav_by_name.get(Path(name).name)
        if path is None:
            skipped["missing"] += 1
            continue
        if not text:
            skipped["empty"] += 1
            continue
        st = wav_stats(path)
        if not min_dur <= st["duration"] <= max_dur:
            skipped["duration"] += 1
            continue
        if st["peak"] >= 0.999:
            skipped["clipping"] += 1
            continue
        if st["silence_ratio"] > 0.9 or st["rms"] < 0.003:
            skipped["silence"] += 1
            continue
        voice = normalize(text).voice
        if DIGIT_RE.search(voice):
            skipped["digits"] += 1
            continue
        rows.append({
            "audio": str(path), "text": voice, "screen_text": text,
            "duration": round(st["duration"], 3),
            "speaker": speaker_of(name), "source": "openslr-slr80",
            "_rate": st["sample_rate"],
        })
    return rows, skipped


def split_rows(rows: list, val_ratio: float, seed: int) -> tuple[list, list]:
    """Speaker-disjoint deterministic split (whole speakers held out)."""
    speakers = sorted({r["speaker"] for r in rows})
    rng = random.Random(seed)
    order = speakers[:]
    rng.shuffle(order)
    target = max(1, int(len(rows) * val_ratio))
    val_speakers, count = set(), 0
    for sp in order:
        if count >= target or len(val_speakers) >= len(speakers) - 1:
            break
        val_speakers.add(sp)
        count += sum(1 for r in rows if r["speaker"] == sp)
    train = [r for r in rows if r["speaker"] not in val_speakers]
    val = [r for r in rows if r["speaker"] in val_speakers]
    key = lambda r: hashlib.sha256(r["audio"].encode()).hexdigest()  # noqa: E731
    return sorted(train, key=key), sorted(val, key=key)


def add_refs(train: list, ref_ratio: float, seed: int) -> None:
    rng = random.Random(seed + 1)
    by_speaker: dict[str, list] = {}
    for r in train:
        by_speaker.setdefault(r["speaker"], []).append(r)
    for r in train:
        peers = [p for p in by_speaker[r["speaker"]] if p is not r]
        if peers and rng.random() < ref_ratio:
            ref = rng.choice(peers)
            r["ref_audio"] = ref["audio"]
            r["ref_duration"] = ref["duration"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True,
                    help="extracted SLR80 dir (contains line_index.tsv + wavs)")
    ap.add_argument("--out-dir", default="data")
    ap.add_argument("--val-ratio", type=float, default=0.05)
    ap.add_argument("--ref-ratio", type=float, default=0.4)
    ap.add_argument("--min-duration", type=float, default=1.0)
    ap.add_argument("--max-duration", type=float, default=20.0)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    rows, skipped = load_rows(Path(args.data_dir),
                              args.min_duration, args.max_duration)
    if len(rows) < 10:
        raise SystemExit(f"only {len(rows)} usable clips; skipped={skipped}")
    rates = sorted({r.pop("_rate") for r in rows})
    train, val = split_rows(rows, args.val_ratio, args.seed)
    add_refs(train, args.ref_ratio, args.seed)

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [("train.jsonl", train), ("val.jsonl", val)]:
        with open(out / name, "w", encoding="utf-8") as f:
            for row in data:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    def hours(data): return sum(r["duration"] for r in data) / 3600
    print(f"usable {len(rows)} clips, {hours(rows):.2f} h, "
          f"speakers {len({r['speaker'] for r in rows})}, rates {rates}")
    print(f"train {len(train)} ({hours(train):.2f} h) / "
          f"val {len(val)} ({hours(val):.2f} h, speakers "
          f"{sorted({r['speaker'] for r in val})})")
    print(f"skipped {skipped}")


if __name__ == "__main__":
    main()
