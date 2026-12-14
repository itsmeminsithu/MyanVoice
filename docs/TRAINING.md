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
