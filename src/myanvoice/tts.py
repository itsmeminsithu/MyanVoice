"""Burmese narration synthesis on top of VoxCPM2.

The heavy dependency (voxcpm + PyTorch + CUDA) is imported lazily so the
text pipeline works on any machine.
"""

from __future__ import annotations

from .normalize import normalize, split_sentences
from .voices import DEFAULT_VOICE, VOICES

BASE_MODEL = "openbmb/VoxCPM2"

# Voice A: the standard MyanVoice narrator.
NARRATOR_STYLE = VOICES[DEFAULT_VOICE]


class MyanVoice:
    """Burmese-only narration TTS.

    >>> tts = MyanVoice()                      # downloads VoxCPM2 weights
    >>> tts.speak("ပထမဆုံး အကြိမ် ဖြစ်ပါတယ်။", "out.wav")
    >>> tts.speak(text, "out.wav", reference_wav="my-voice.wav")  # cloning
    """

    def __init__(self, model_id: str = BASE_MODEL, voice: str = DEFAULT_VOICE, style: str | None = None):
        try:
            from voxcpm import VoxCPM
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "voxcpm is not installed. Run: pip install 'myanvoice[tts]' "
                "(requires Python >=3.10, PyTorch >=2.5, CUDA >=12, ~8GB VRAM)"
            ) from exc
        self.model = VoxCPM.from_pretrained(model_id, load_denoiser=False)
        self.style = style or VOICES[voice]
        self.voice = voice

    def speak(
        self,
        text: str,
        output_path: str,
        reference_wav: str | None = None,
        cfg_value: float = 2.0,
        inference_timesteps: int = 10,
    ) -> str:
        """Synthesize Burmese narration sentence by sentence to one WAV."""
        import numpy as np
        import soundfile as sf

        sample_rate = self.model.tts_model.sample_rate
        chunks = []
        silence = np.zeros(int(sample_rate * 0.4), dtype=np.float32)
        for sentence in split_sentences(text):
            voice_text = normalize(sentence).voice
            kwargs: dict = {
                "text": f"({self.style}){voice_text}",
                "cfg_value": cfg_value,
                "inference_timesteps": inference_timesteps,
            }
            if reference_wav:
                # Only clone a voice you own or have explicit consent for.
                kwargs["reference_wav_path"] = reference_wav
            chunks.append(self.model.generate(**kwargs))
            chunks.append(silence)
        wav = np.concatenate(chunks[:-1]) if len(chunks) > 1 else chunks[0]
        sf.write(output_path, wav, sample_rate)
        return output_path
