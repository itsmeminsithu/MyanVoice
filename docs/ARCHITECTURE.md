# How speech language models work — and MyanVoice's design

A summary of the main open architectures, from their papers, and why
MyanVoice is built the way it is. Full citations in RESEARCH.md.

## Families of TTS models

1. **Statistical parametric (HMM)** — Thu et al. (2015), first Myanmar
   TTS: text normalization → syllable breaking → G2P (PBSMT, 91%) → HMM
   acoustic model with tone in the phonemes. MOS 3.3 vs human 4.7.
   Lesson: syllable breaking and tone handling are essential for Burmese.
2. **End-to-end neural (Tacotron2 + vocoder)** — Hlaing & Pa (2024):
   Tacotron2 + HiFi-GAN, MOS 4.37 on small Myanmar data.
   Lesson: neural vocoders decide fidelity.
3. **VITS (MMS)** — one network, text → waveform, per-language
   checkpoints for 1,000+ languages (Pratap et al. 2023). Burmese exists
   but CC-BY-NC and a single fixed voice. Lesson: coverage ≠ control.
4. **Style diffusion (StyleTTS2 / Kokoro-82M)** — phonemes in, style
   vector by diffusion, iSTFTNet vocoder; tiny and fast, but needs a
   Burmese phonemizer (G2P) first and has no zero-shot cloning.
5. **Flow matching (F5-TTS, CosyVoice 2)** — zero-shot cloning from a
   short reference; strong, but Burmese is not a supported language.
6. **Diffusion-autoregressive foundation model (VoxCPM2)** — Zhou et al.
   (2026), arXiv:2606.06928: TSLM (text-semantic LM) → FSQ bottleneck →
   RALM (residual acoustic LM) → LocDiT diffusion decoder, AudioVAE V2
   16 kHz in / 48 kHz out, 2B params, 2M+ hours, 30 languages including
   Burmese, voice design + controllable cloning, Apache-2.0.

## MyanVoice design (open-source, non-commercial project, free for all)

```
Burmese text
  → normalization (numbers/years as words, screen/voice split)
  → pronunciation lexicon (native-ear exact rules, unit-tested)
  → syllable segmentation (coverage-checked corpus design)
  → VoxCPM2 base / MyanVoice fine-tune (LoRA r=64, then full)
  → voices: narrator M/F, elderly M/F, young M/F, child story (fictional)
  → export: WAV + MP3 + SRT + timing manifest for video projects
  → release gate: native-ear hard-word benchmark must pass in full
```

Principles: no fake weights; consented data only; every pronunciation
correction becomes a test; code MIT, base model Apache-2.0, dataset
licenses tracked per source; anyone may use, study, and build on it.
