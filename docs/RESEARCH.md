# Research basis for MyanVoice

Why MyanVoice exists: many speech/language models exist, but few support
Burmese, and the ones that do often cannot pronounce Burmese exactly
(အတိအကျ). This document records the papers and datasets MyanVoice builds
on, and the design decisions taken from them.

## 1. Burmese is low-resource for speech

- Oo et al. (2020), *Burmese Speech Corpus, Finite-State Text Normalization
  and Pronunciation Grammars with an Application to Text-to-Speech*,
  LREC 2020, pp. 6328–6339. Google Research released an open-source
  crowdsourced multi-speaker Burmese corpus plus finite-state text
  normalization and grapheme-to-phoneme (G2P) grammars, noting these are
  "necessary (but not sufficient)" for high-quality Burmese TTS and that
  Burmese is low-resource for free linguistic data.
  https://aclanthology.org/2020.lrec-1.777.pdf
- That corpus is OpenSLR **SLR80**, CC BY-SA 4.0, manually quality-checked
  WAV + TSV transcripts. The paper's release was female recordings;
  secondary reports of total hours vary (~4–10 h), so verify the current
  archive before training and keep attribution/share-alike obligations.
  https://www.openslr.org/80
- Mozilla Common Voice has **0 validated hours** of Burmese (checked
  2026-12-03 in secondary statistics; Burmese still in progress), so
  almost all Burmese speech data must be collected new.
- FLEURS (Conneau et al.) includes Burmese (`mya_Mymr`, ~864 utterances,
  CC BY 4.0) — useful for evaluation, too small and read-style for a
  narration voice by itself.

**Decision:** MyanVoice collects its own consented narration dataset
(docs/DATASET.md) and treats SLR80/FLEURS as auxiliary/evaluation data
with license tracking, never as silently-scraped training data.

## 2. Text normalization + pronunciation are first-class

Oo et al. show Burmese TTS needs dedicated text normalization (numbers,
abbreviations → spoken words) and pronunciation (G2P) components because
Burmese is tonal and its spelling-to-sound mapping is non-trivial.

**Decision:** MyanVoice's first release is exactly that layer —
`src/myanvoice/normalize.py`: numbers/years/percent as continuous Burmese
words, a native-ear pronunciation lexicon (`ပထမဆုံး`, `ဆံတော်`,
`ပုဂံ အင်ပါယာ`, `ပိတောက်`, `ရေစိုရွှဲ`…), and screen/voice text
separation. Every correction becomes a unit test and a hard-word
evaluation line. This is the part multilingual models get wrong.

## 3. Earlier Myanmar TTS systems

- Hlaing & Pa, *GAN based Neural Vocoder for Myanmar End-to-End Speech
  Synthesis* (ICNLSP 2024): Tacotron2 + HiFi-GAN reached MOS 4.37 on a
  small Myanmar dataset, showing neural vocoders matter for fidelity.
  https://aclanthology.org/2024.icnlsp-1.3.pdf
- Meta MMS (Pratap et al. 2023, *Scaling Speech Technology to 1,000+
  Languages*) ships a Burmese VITS checkpoint `facebook/mms-tts-mya`,
  but under **CC-BY-NC 4.0** (non-commercial) and as a single fixed voice
  with no narration control. Useful baseline, not a foundation for an
  open commercial-friendly narration model.
  https://huggingface.co/facebook/mms-tts-mya/blob/main/README.md

## 4. Base model choice: VoxCPM2

- Zhou et al. (2026), *VoxCPM2 Technical Report*, arXiv:2606.06928.
  2B parameters, 30 languages including Burmese, trained on 2M+ hours,
  hierarchical diffusion-autoregressive architecture (TSLM → FSQ → RALM →
  LocDiT), AudioVAE V2 encodes 16 kHz / decodes 48 kHz, natural-language
  voice design, controllable cloning, Apache-2.0 weights + fine-tuning
  code. Internal 30-language average WER 1.68% (not a Burmese-specific
  pronunciation guarantee — hence MyanVoice's own hard-word gate).
  https://arxiv.org/abs/2606.06928
- Alternatives considered: F5-TTS (flow-matching, zero-shot) and
  CosyVoice 2 (LLM + flow matching) are strong but do not list Burmese
  among their supported languages; VoxCPM2 does, and its LoRA/full
  fine-tuning path is documented (~20 GB / ~40 GB VRAM).

**Decision:** fine-tune VoxCPM2 on Burmese narration (LoRA r=64 for
language/style adaptation), do not train a foundation model from scratch.

## 5. Voices: male, female, elderly, youthful

VoxCPM2 voice design creates voices from text descriptions, and
controllable cloning steers a consented reference voice. MyanVoice defines
fictional personas in `src/myanvoice/voices.py`: narrator male/female,
elderly male/female, young male/female, and a fictional youthful
story-character voice for children's education.

Safeguards: never clone a real person without explicit consent; never
clone or impersonate a real child; no training on minors' recordings
without guardian consent and ethics review; disclose AI-generated audio.

## 6. Evaluation: exact pronunciation or it does not ship

Public benchmarks report WER/MOS, but a narration model can score well
and still say `အမဆုံး` instead of `ပထမဆုံး`. MyanVoice therefore gates
every checkpoint on a native-ear hard-word benchmark
(`data/hard_words.jsonl`, `scripts/evaluate.py`): every hard word,
number, year, and name must pass by ear on held-out sentences.
Measurement (14–17 chars/sec, pause length) guides take selection;
the native ear decides.

## References

1. Oo, Y. M. et al. (2020). Burmese Speech Corpus, Finite-State Text
   Normalization and Pronunciation Grammars with an Application to
   Text-to-Speech. LREC 2020. https://aclanthology.org/2020.lrec-1.777.pdf
2. OpenSLR SLR80, Crowdsourced high-quality Burmese speech data set,
   CC BY-SA 4.0. https://www.openslr.org/80
3. Hlaing, A. M. & Pa, W. (2024). GAN based Neural Vocoder for Myanmar
   End-to-End Speech Synthesis. https://aclanthology.org/2024.icnlsp-1.3.pdf
4. Pratap, V. et al. (2023). Scaling Speech Technology to 1,000+ Languages
   (MMS). Burmese checkpoint: facebook/mms-tts-mya, CC-BY-NC 4.0.
5. Zhou, Y. et al. (2026). VoxCPM2 Technical Report. arXiv:2606.06928.
   https://arxiv.org/abs/2606.06928
6. Conneau, A. et al. FLEURS: Few-shot Learning Evaluation of Universal
   Representations of Speech. CC BY 4.0.
7. VoxCPM fine-tuning guide (LoRA/full, data format, VRAM):
   https://voxcpm.readthedocs.io/en/latest/finetuning/finetune.html
