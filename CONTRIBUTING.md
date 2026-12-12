# Contributing to MyanVoice

MyanVoice is a non-commercial open-source project for everyone: a
Burmese-only narration speech model with exact pronunciation (အတိအကျ).

Ways to help, in order of impact:

1. **Pronunciation reports** — a word the voice says wrong, with the
   correct pronunciation. It becomes a lexicon entry, a unit test, and a
   hard-word evaluation line.
2. **Consented voice recordings** — read `data/recording_prompts.txt`
   and `data/sentence_bank.txt` (see docs/DATASET.md for consent + spec).
   Male, female, elderly, and young adult voices are all needed.
   Never submit a real child's voice or anyone's voice without consent.
3. **Sentence bank** — original Burmese sentences (no copied text),
   especially history, education, place names, numbers, and tones.
4. **Code** — normalization, syllable segmentation, export, training.
   Run the tests: `PYTHONPATH=src python -m pytest tests/ -q`
5. **Evaluation** — listen to hard-word takes and mark pass/fail by ear.

Rules: no scraped copyrighted text or audio; disclose AI-generated
audio; never impersonate a real person.
