#!/usr/bin/env python3
"""Build VoxCPM-format train/val manifests from Burmese recordings.

Input:
  --audio-dir     folder of WAV clips, one sentence per clip (3-30s)
  --transcripts   TSV with columns: filename <TAB> exact Burmese transcript

Output: data/train.jsonl + data/val.jsonl in upstream format:
  {"audio": "...", "text": "...", "duration": 4.2, "ref_audio": "..."}

30-50% of samples get a same-speaker ref_audio (upstream recommendation),
so the model keeps both zero-shot and reference-cloning ability.
Transcripts must match the audio verbatim (အတိအကျ) — a wrong transcript
teaches wrong pronunciation.
"""

from __future__ import annotations

import argparse
import json
import random
import wave
from pathlib import Path


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio-dir", required=True)
    ap.add_argument("--transcripts", required=True)
    ap.add_argument("--out-dir", default="data")
    ap.add_argument("--val-ratio", type=float, default=0.05)
    ap.add_argument("--ref-ratio", type=float, default=0.4)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    audio_dir = Path(args.audio_dir)
    rows = []
    for line in Path(args.transcripts).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, text = line.split("\t", 1)
        path = audio_dir / name.strip()
        if not path.exists():
            raise SystemExit(f"missing audio file: {path}")
        duration = wav_duration(path)
        if not 1.0 <= duration <= 30.0:
            print(f"skip {name}: {duration:.1f}s outside 1-30s")
            continue
        rows.append({"audio": str(path), "text": text.strip(), "duration": round(duration, 3)})

    if len(rows) < 10:
        raise SystemExit(f"only {len(rows)} usable clips; record more (see docs/DATASET.md)")

    rng = random.Random(args.seed)
    rng.shuffle(rows)
    n_val = max(1, int(len(rows) * args.val_ratio))
    val, train = rows[:n_val], rows[n_val:]

    for row in train:
        if rng.random() < args.ref_ratio:
            ref = rng.choice(train)
            if ref is not row:
                row["ref_audio"] = ref["audio"]
                row["ref_duration"] = ref["duration"]

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [("train.jsonl", train), ("val.jsonl", val)]:
        with open(out / name, "w", encoding="utf-8") as f:
            for row in data:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    total_min = sum(r["duration"] for r in rows) / 60
    print(f"{len(train)} train / {len(val)} val clips, {total_min:.1f} minutes total")


if __name__ == "__main__":
    main()
