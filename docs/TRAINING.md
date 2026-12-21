# Training MyanVoice — Burmese အတိအကျ (exact pronunciation)

Goal: a Burmese narration model that pronounces exactly right, not
approximately. Training is fine-tuning of VoxCPM2 (2B, Apache-2.0, already
supports Burmese) on consented Burmese narration data. Training a 2B model
from scratch is not realistic or necessary; fine-tuning is the correct path.

## Hardware (upstream figures)

| Method | VRAM | When |
|---|---|---|
| Inference | ~8 GB | generating narration |
| LoRA fine-tuning | ~20 GB | first Burmese checkpoint |
| Full fine-tuning | ~40 GB | after LoRA proves the dataset |

A single rented/cloud GPU (e.g. A100 40GB or RTX 4090 24GB for LoRA) is enough.
This repo's text pipeline and dataset tools run on CPU anywhere.

## Steps

1. **Data** — record/collect narration per [DATASET.md](DATASET.md).
   Minimum to start: 5–10 minutes clean single-speaker audio.
   Target for a real language model: 5–20+ hours, multiple consented speakers.
2. **Manifest**
   ```bash
   python scripts/prepare_dataset.py --audio-dir data/raw --transcripts data/transcripts.tsv
   voxcpm validate --manifest data/train.jsonl --sample-rate 16000
   ```
3. **Train LoRA** (inside a VoxCPM checkout)
   ```bash
   git clone https://github.com/OpenBMB/VoxCPM.git
   cp configs/voxcpm2_burmese_lora.yaml VoxCPM/conf/
   cd VoxCPM
   python scripts/train_voxcpm_finetune.py --config_path conf/voxcpm2_burmese_lora.yaml
   ```
   Language/style adaptation: LoRA `r=64`. Single-speaker clone: `r=32`.
4. **Evaluate by ear — the release gate**
   ```bash
   python scripts/evaluate.py --model checkpoints/myanvoice_lora
   ```
   A native listener checks every hard word (`ပထမဆုံး`, `ဆံတော်`,
   `ပုဂံ အင်ပါယာ`, `ပိတောက်`, `ရေစိုရွှဲ`, numbers, years…).
   **No checkpoint is released while any hard word fails.**
   Measurement (speed 14–17 chars/sec, pauses) guides take selection;
   the native ear decides.
5. **Iterate** — every mispronunciation found by ear goes into
   `data/hard_words.jsonl` and, if it is a text-side fix, into the
   pronunciation lexicon in `src/myanvoice/normalize.py` with a test.
6. **Publish** — checkpoint + model card (data hours, speakers, consent,
   hard-word pass rate, known failures) on Hugging Face; code stays here.

## Narration rules the model must learn

- One sentence per synthesis call, under ~100 Burmese characters.
- Energetic, active narrator (voice A) — never slow, never dull.
- Numbers/years as continuous Burmese words.
- Continuous words stay continuous: `ပထမဆုံး`, `ဆံတော်`, `ဦးပိန်တံတား`.
- Screen text (subtitles) and voice text stay separate.

## No-GPU plan (2026-12-13)
1. Inference: Hugging Face Space with ZeroGPU (free, queue) — code in `space/`.
2. LoRA training: Kaggle free GPU (~30 h/week) or Colab free T4 (16 GB,
   tight for 20 GB LoRA — use smaller batch/accumulation) once consented
   narration data exists; OpenSLR SLR80 (CC BY-SA) as bootstrap data.
3. Panel keeps working via the public demo meanwhile.
- HF account itsmeminsithu created 2026-12-14; Gradio/Docker Spaces now
  require paid PRO, so live Space is Static (Studio panel):
  https://huggingface.co/spaces/itsmeminsithu/MyanVoice

## OpenSLR SLR80 bootstrap data (verified 2026-12-21)

Primary source: https://www.openslr.org/80 — "Crowdsourced high-quality
Burmese speech data set", licence **CC BY-SA 4.0** (Attribution-ShareAlike
4.0 International), copyright 2018–2019 Google, Inc., manually quality
checked (errors possible). Cite Oo et al. 2020 (LREC, aclanthology
2020.lrec-1.777) in publications.

Measured locally from `my_mm_female.zip` (948,181,015 bytes, sha256
`a7cdcaa5e06864e02fa18fc0fe9595feadf332d6a63aadc01ce51a24969a2708`):
only the **female** recordings are released (no male archive). Flat
layout: 2,530 wav files + `line_index.tsv` (FileID without extension
<TAB> transcription) + `LICENSE`. 20 anonymized female speakers
(`bur_<speaker>_<id>.wav`, 29–290 clips each), 48 kHz mono, transcripts
20–135 chars, no digits or Latin letters in transcripts.

`scripts/prepare_openslr80.py` filters duration 1–20 s, clipping
(peak ≥ 0.999), near-silence and leftover digits in normalized voice
text, then makes a deterministic **speaker-disjoint** split:

```bash
python scripts/prepare_openslr80.py \
  --data-dir data/raw/slr80/extracted --out-dir data
# usable 2527 clips, 4.11 h, speakers 20, rates [48000]
# train 2353 (3.84 h) / val 174 (0.27 h, speakers 4632, 9762)
# skipped: 3 clipping, everything else 0
```

Manifests (`data/train.jsonl`, `data/val.jsonl`) and audio stay
gitignored — never commit them. 4.11 h of multi-speaker female read
speech is a real bootstrap for Burmese pronunciation adaptation
(v0.3-stage size), but it is not energetic documentary narration and
covers no male/elderly/child voices; consented narration recording is
still needed for those.

### Licence obligations (be precise)

- CC BY-SA 4.0 requires attribution (Google, Inc. / Oo et al. 2020 /
  OpenSLR SLR80), a licence link, and indicating changes.
- Share-alike: adapted material must be distributed under CC BY-SA 4.0.
  Whether trained model weights are "adapted material" is not settled
  law; the safe course is to release any checkpoint trained on SLR80
  under **CC BY-SA 4.0** with attribution, and not to claim MIT/Apache
  terms for those weights. Repo code stays MIT; VoxCPM2 base stays
  Apache-2.0. Redistributed manifests/transcripts derived from SLR80
  are likewise share-alike.

### GPU reality check (checked 2026-12-21)

VoxCPM2 LoRA needs ~20 GB VRAM (upstream figure above). Free tiers give
16 GB **per card**: Kaggle T4×2 (two separate 16 GB cards, ~30 GPU-h/week,
phone verification for GPU/internet) and Colab free single T4 (not
guaranteed). Two 16 GB cards do not pool into one 32 GB device for a
single training process, so free tier is **below** the recorded LoRA
requirement. Options, in order:

1. Try Kaggle T4 with reduced memory: batch 1 + higher grad accumulation,
   LoRA r=32, gradient checkpointing / 8-bit optimizer if the upstream
   trainer supports them. May OOM; unproven until run.
2. Rent a 24 GB+ GPU (RTX 4090 / A100) for a few hours — user pays and
   chooses; never paid for him.
3. HF PRO / paid Spaces GPU — only if the user chooses to subscribe.

Blocker needing the user: a Kaggle account (phone-verified) to run the
free attempt, or his choice of a paid GPU. No trained weights exist yet.
