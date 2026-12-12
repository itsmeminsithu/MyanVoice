"""MyanVoice voice profiles: male, female, elderly, and youthful story voices.

These are fictional voice-design descriptions for the base model, and the
target personas for fine-tuning. They are not clones of any real person.
A real person's voice is only ever used with that person's explicit consent.

Child/youthful profile safeguard: ``child_story`` is a fictional,
non-identifiable story-character voice for education/narration only.
MyanVoice never clones a real child, never trains on a minor's recordings
without guardian consent and ethics review, and must never be used to
impersonate a child or deceive anyone.
"""

VOICES: dict[str, str] = {
    "narrator_male": (
        "An energetic young Burmese man, lively documentary narrator, "
        "active and engaging, clear Burmese pronunciation, dynamic pitch "
        "with strong emphasis, never slow, never dull, never flat"
    ),
    "narrator_female": (
        "An energetic young Burmese woman, lively documentary narrator, "
        "warm and engaging, clear Burmese pronunciation, dynamic pitch "
        "with strong emphasis, never slow, never dull, never flat"
    ),
    "elderly_male": (
        "A kind elderly Burmese man in his seventies, wise storyteller, "
        "warm deep voice, gentle pace, very clear Burmese pronunciation"
    ),
    "elderly_female": (
        "A kind elderly Burmese woman in her seventies, wise storyteller, "
        "warm gentle voice, gentle pace, very clear Burmese pronunciation"
    ),
    "child_story": (
        "A bright, playful, fictional young story-character voice for "
        "children's education narration, cheerful and curious, very clear "
        "Burmese pronunciation, not imitating any real child"
    ),
    "young_male": (
        "A cheerful Burmese man in his twenties, friendly conversational "
        "voice, clear Burmese pronunciation, natural and relaxed"
    ),
    "young_female": (
        "A cheerful Burmese woman in her twenties, friendly conversational "
        "voice, clear Burmese pronunciation, natural and relaxed"
    ),
}

DEFAULT_VOICE = "narrator_male"
