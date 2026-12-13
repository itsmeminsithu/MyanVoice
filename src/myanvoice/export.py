"""Text in -> Burmese narration audio out, ready for AI video projects.

Exports WAV + MP3 + SRT subtitles + a JSON manifest with per-sentence
timing, so the audio drops straight into a video editor or an automated
video pipeline.

Engines:
- ``space`` (default): official VoxCPM2 Hugging Face demo, no GPU needed.
  Only the text and voice description are sent (plus a reference clip if
  you explicitly pass one).
- ``local``: your own GPU + VoxCPM2 / fine-tuned MyanVoice checkpoint.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import time
from pathlib import Path

from .normalize import normalize, split_sentences
from .voices import DEFAULT_VOICE, VOICES

VOICE_LABELS = {
    "narrator_male": "ယောက်ျားလေး narrator (A)",
    "narrator_female": "မိန်းကလေး narrator",
    "elderly_male": "အဘိုး အသံ",
    "elderly_female": "အဘွား အသံ",
    "child_story": "ကလေး story အသံ (fictional)",
    "young_male": "လူငယ် ယောက်ျားလေး",
    "young_female": "လူငယ် မိန်းကလေး",
}

GAP_SECONDS = 0.4


def _duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def _cps(text: str, seconds: float) -> float:
    return len(text.replace(" ", "")) / seconds if seconds else 999.0


def _pick_take(candidates: list[tuple[Path, float]], text: str) -> tuple[Path, float]:
    """Prefer 14-17 chars/sec; reject >19 when an alternative exists."""
    scored = sorted(candidates, key=lambda c: abs(_cps(text, c[1]) - 15.5))
    for path, seconds in scored:
        if _cps(text, seconds) <= 19:
            return path, seconds
    return scored[0]


def _space_generate(voice_text: str, voice: str, reference: str | None) -> Path:
    from gradio_client import Client, handle_file

    client = Client("OpenBMB/VoxCPM-Demo")
    result = client.predict(
        text_input=voice_text,
        control_instruction=VOICES[voice],
        reference_wav_path_input=handle_file(reference) if reference else None,
        use_prompt_text=False,
        prompt_text_input="",
        cfg_value_input=2.0,
        do_normalize=False,
        denoise=False,
        api_name="/generate",
    )
    return Path(result)


def _srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def export_narration(
    text: str,
    out_dir: str | Path,
    voice: str = DEFAULT_VOICE,
    basename: str = "narration",
    engine: str = "space",
    reference: str | None = None,
    takes: int = 1,
    pause_between_calls: float = 11.0,
) -> dict:
    """Generate narration and export wav/mp3/srt/manifest. Returns paths."""
    if voice not in VOICES:
        raise ValueError(f"unknown voice {voice!r}; choose from {sorted(VOICES)}")
    out = Path(out_dir)
    work = out / "_takes"
    work.mkdir(parents=True, exist_ok=True)

    # Short text: ONE generation call = one guaranteed-consistent voice.
    # Sentence-by-sentence (with reference anchoring) only for long text.
    if engine == "space" and reference is None and len(text) <= 300:
        sentences = [text]
    else:
        sentences = split_sentences(text)
    if not sentences:
        raise ValueError("empty text")

    local_tts = None
    if engine == "local":
        from .tts import MyanVoice

        local_tts = MyanVoice(voice=voice)

    segments: list[dict] = []
    clock = 0.0
    for i, sentence in enumerate(sentences):
        norm = normalize(sentence)
        candidates: list[tuple[Path, float]] = []
        for take in range(takes):
            if engine == "space":
                raw = _space_generate(norm.voice, voice, reference)
                dest = work / f"s{i:02d}_take{take}.wav"
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-i", str(raw),
                     "-ar", "48000", "-ac", "1", str(dest)], check=True)
                if pause_between_calls:
                    time.sleep(pause_between_calls)
            else:
                dest = work / f"s{i:02d}_take{take}.wav"
                local_tts.speak(sentence, str(dest), reference_wav=reference)
            candidates.append((dest, _duration(dest)))
        best, seconds = _pick_take(candidates, norm.voice)
        # ONE consistent voice for the whole file: anchor every later
        # sentence to the first picked take as reference audio, so the
        # voice identity cannot drift between front and back parts.
        if reference is None and engine == "space":
            reference = str(best)
        segments.append({
            "index": i, "screen": norm.screen, "voice": norm.voice,
            "file": str(best), "start": round(clock, 3),
            "end": round(clock + seconds, 3), "duration": round(seconds, 3),
            "cps": round(_cps(norm.voice, seconds), 2),
        })
        clock += seconds + GAP_SECONDS

    # Join with 0.4s silence gaps -> final WAV + MP3 for video editing.
    silence = work / "silence.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "anullsrc=r=48000:cl=mono", "-t", str(GAP_SECONDS), str(silence)],
        check=True)
    concat_list = work / "concat.txt"
    lines: list[str] = []
    for j, seg in enumerate(segments):
        if j:
            lines.append(f"file '{silence.resolve()}'")
        lines.append(f"file '{Path(seg['file']).resolve()}'")
    concat_list.write_text("\n".join(lines), encoding="utf-8")

    wav = out / f"{basename}.wav"
    mp3 = out / f"{basename}.mp3"
    subprocess.run(
        # Loudness-normalize for narration (-16 LUFS) + gentle highpass.
        ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(concat_list), "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11",
         "-ar", "48000", "-ac", "1", str(wav)], check=True)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(wav),
         "-codec:a", "libmp3lame", "-b:a", "192k", str(mp3)], check=True)

    srt = out / f"{basename}.srt"
    srt.write_text(
        "\n".join(
            f"{seg['index'] + 1}\n{_srt_time(seg['start'])} --> {_srt_time(seg['end'])}\n{seg['screen']}\n"
            for seg in segments),
        encoding="utf-8")

    manifest = out / f"{basename}.json"
    manifest.write_text(json.dumps(
        {"voice": voice, "engine": engine, "segments": segments},
        ensure_ascii=False, indent=2), encoding="utf-8")

    return {"wav": str(wav), "mp3": str(mp3), "srt": str(srt),
            "manifest": str(manifest), "segments": segments}
