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
        "One consistent voice throughout: an energetic Burmese man in his late twenties, lively documentary narrator, "
        "active and engaging, clear Burmese pronunciation, dynamic pitch "
        "with strong emphasis, never slow, never dull, never flat"
    ),
    "narrator_female": (
        "One consistent voice throughout: an soft, gentle, sweet-voiced Burmese woman in her late twenties, warm documentary narrator, "
        "warm and engaging, clear Burmese pronunciation, dynamic pitch "
        "with strong emphasis, never slow, never dull, never flat"
    ),
    "elderly_male": (
        "One consistent voice throughout: a kind elderly Burmese man in his seventies, wise storyteller, "
        "warm deep voice, gentle pace, very clear Burmese pronunciation"
    ),
    "elderly_female": (
        "One consistent voice throughout: a soft, gentle, kind elderly Burmese woman in her seventies, wise storyteller, "
        "warm gentle voice, gentle pace, very clear Burmese pronunciation"
    ),
    "child_story": (
        "One consistent voice throughout: a bright, playful, fictional young story-character voice for "
        "children's education narration, cheerful and curious, very clear "
        "Burmese pronunciation, not imitating any real child"
    ),
    "young_male": (
        "One consistent voice throughout: a cheerful Burmese man in his early twenties, friendly conversational "
        "voice, clear Burmese pronunciation, natural and relaxed"
    ),
    "young_female": (
        "One consistent voice throughout: a soft, gentle, sweet-voiced Burmese woman in her early twenties, friendly conversational "
        "voice, clear Burmese pronunciation, natural and relaxed"
    ),
}

DEFAULT_VOICE = "narrator_male"
