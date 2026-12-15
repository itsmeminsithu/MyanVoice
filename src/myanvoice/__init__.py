"""MyanVoice — open-source Burmese-only narration TTS."""

from .normalize import Normalized, normalize, number_to_burmese, split_sentences
from .voices import VOICES

__version__ = "0.2.14"
__all__ = ["Normalized", "normalize", "number_to_burmese", "split_sentences", "VOICES", "__version__"]
