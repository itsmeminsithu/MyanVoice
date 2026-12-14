# MyanVoice 🇲🇲

**Open-source Burmese-only narration text-to-speech.**

🎙️ **Live panel (TTS + STT): https://itsmeminsithu.github.io/MyanVoice/** — type Burmese, pick a voice, generate, play, and save the audio file. Or speak Burmese and get text back.

MyanVoice is a Burmese language layer and fine-tuning project built on
[OpenBMB VoxCPM2](https://github.com/OpenBMB/VoxCPM) (Apache-2.0).
VoxCPM2 already supports Burmese among its 30 languages — MyanVoice makes it
*good at Burmese narration only*: correct pronunciation, natural numbers and
years, an energetic documentary narrator voice, and a training pipeline to
fine-tune a dedicated Burmese model.

> **Honest status (v0.2.11):** this repo does **not** yet contain trained
> Burmese weights. It contains the working Burmese text pipeline, the
> pronunciation system learned from real narration production, the dataset
> tools, and the LoRA/full fine-tuning configs. Training the first Burmese
> LoRA checkpoint is the next milestone (see [docs/ROADMAP.md](docs/ROADMAP.md)).
> We do not claim a model we have not trained.

## Why Burmese-only?

General multilingual TTS reads Burmese, but narration fails on small things:

- `ပထမဆုံး` must be spoken as one continuous word — never `ပထမ ဆုံး`, and
  never dropping the first syllable (`အမဆုံး`).
- `ဆံတော်` is continuous — never `ဆံ တော်`.
- `ပုဂံ အင်ပါယာ`, `ပိတောက်`, `ရေစိုရွှဲ`, `ဦးပိန်တံတား` — names and
  hard words need a pronunciation lexicon, not luck.
- Numbers and years must be spoken as continuous Burmese words:
  `1086` → `တစ်ထောင့်ရှစ်ဆယ့်ခြောက်`, `25%` → `နှစ်ဆယ့်ငါး ရာခိုင်နှုန်း`.
- Subtitles and voice text are different: the screen keeps normal spelling,
  the voice gets pronunciation aids. MyanVoice keeps both (`screen` / `voice`).

## Quick start (text pipeline, no GPU)

```bash
pip install -e .
myanvoice normalize "ပထမဆုံး အကြိမ် 1985 ခုနှစ်မှာ 25% တိုးလာပြီး ဒါကြောင့် နိုဘယ်ဆု ရခဲ့တယ်။"
```

```python
from myanvoice import normalize

result = normalize("ဦးပိန်တံတားကို 1086 တိုင်နဲ့ ဆောက်ခဲ့တယ်။")
print(result.screen)  # subtitle spelling, digits kept
print(result.voice)   # what is sent to the TTS engine
```

## Generate speech (GPU)

Requirements follow upstream VoxCPM2: Python ≥ 3.10, PyTorch ≥ 2.5,
CUDA ≥ 12.0, ~8 GB VRAM for inference.

```bash
pip install -e ".[tts]"
myanvoice speak "ပုဂံ အင်ပါယာဟာ ပထမဆုံး မြန်မာ အင်ပါယာ ဖြစ်ပါတယ်။" -o out.wav
myanvoice speak "သင်္ကြန် ရောက်ရင် ပိတောက်ပန်းတွေ ပွင့်လာပါတယ်။" \
    --reference my-voice.wav -o out.wav   # clone a voice you have rights to
```

Voices (`--voice`): `narrator_male` (default, voice A), `narrator_female`,
`elderly_male`, `elderly_female`, `young_male`, `young_female`, and
`child_story` — a fictional youthful story-character voice for children's
education (never a clone of a real child; see src/myanvoice/voices.py).

Research basis, papers, datasets and design decisions:
[docs/RESEARCH.md](docs/RESEARCH.md)

## Studio: type text, export narration (for AI video projects)

No GPU needed — uses the official VoxCPM2 demo, with MyanVoice Burmese
normalization in front of it:

```bash
pip install -e ".[app]"
python app.py            # web UI at http://localhost:7860

# or from the command line:
myanvoice export "ပုဂံ အင်ပါယာဟာ ပထမဆုံး မြန်မာ အင်ပါယာ ဖြစ်ပါတယ်။" \
    --voice narrator_female -o exports/
myanvoice export --file script.txt --voice elderly_male --takes 3 -o exports/
```

Every export contains `narration.wav` + `narration.mp3` (drop into your
video editor), `narration.srt` (timed Burmese subtitles), and
`narration.json` (per-sentence timing manifest for automated pipelines).

## Train a Burmese model

MyanVoice fine-tunes VoxCPM2 on Burmese narration data. Upstream guidance:
LoRA needs ~20 GB VRAM, full fine-tuning ~40 GB VRAM; 5–10 minutes of clean
audio can start a single-speaker clone, but a language/narration model wants
much more (see [docs/DATASET.md](docs/DATASET.md)).

```bash
# 1. Record / collect consented Burmese narration (prompts provided)
#    data/recording_prompts.txt
# 2. Build + validate the training manifest
python scripts/prepare_dataset.py --audio-dir data/raw --transcripts data/transcripts.tsv
# 3. Train (inside a VoxCPM checkout, using our config)
cp configs/voxcpm2_burmese_lora.yaml /path/to/VoxCPM/conf/
cd /path/to/VoxCPM
python scripts/train_voxcpm_finetune.py --config_path conf/voxcpm2_burmese_lora.yaml
# 4. Evaluate on held-out hard words
python scripts/evaluate.py --checkpoint checkpoints/myanvoice_lora
```

Full guide: [docs/TRAINING.md](docs/TRAINING.md)

## Project layout

```
src/myanvoice/     Burmese normalization, pronunciation lexicon, TTS wrapper, CLI
data/            hard-word evaluation set, recording prompts, sentence bank (279 lines)
configs/         VoxCPM2 LoRA + full fine-tuning configs for Burmese
scripts/         dataset preparation, evaluation
docs/            research, architecture, dataset, training, roadmap
tests/           unit tests for the Burmese text pipeline
```

## Ethics

- Only train on / clone voices with the speaker's clear consent.
- Do not use MyanVoice to impersonate real people or to create deceptive audio.
- Generated narration should be disclosed as AI-generated where required.

## License

MyanVoice code: MIT. Base model VoxCPM2: Apache-2.0 by OpenBMB.
Dataset contributions keep their own licenses — see docs/DATASET.md.

Built by [Min SiThu](https://github.com/itsmeminsithu) for Burmese narration,
documentary, and education.
