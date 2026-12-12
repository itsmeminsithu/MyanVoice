# Roadmap

- [x] **v0.1 — Burmese text pipeline** (this release): normalization,
      pronunciation lexicon, numbers/years as words, screen/voice split,
      hard-word evaluation set, dataset + training configs, tests.
- [ ] **v0.2 — first trained checkpoint**: 10–30 min consented narration,
      LoRA r=64 on a ~20 GB VRAM GPU, hard-word ear-check published.
- [ ] **v0.3 — narration model**: 2–5 hours, energetic narrator voice A,
      Reels/documentary demo samples, Hugging Face model card.
- [ ] **v0.4 — dataset release**: consented Burmese narration dataset
      (audio + verbatim transcripts) under a clear open license.
- [ ] **v1.0 — Burmese language model**: 10–20+ hours multi-speaker,
      full fine-tune, public weights, pronunciation benchmark.

Every release gate: native-ear hard-word check must pass in full.
No fake weights, no claimed results without audio people can listen to.
