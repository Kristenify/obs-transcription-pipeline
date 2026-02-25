#!/usr/bin/env python3
"""
process_recording.py — OBS .mov recording pipeline
Usage: ./process_recording.py <recording.mov>

Steps:
  1. Extract audio via ffmpeg (WAV 16kHz mono)
  2. Transcribe with faster-whisper
  3. Save to ~/Echanges/transcriptions/YYYY-MM-DD_<name>.txt
"""

import sys
import shutil
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

from faster_whisper import WhisperModel

TRANSCRIPTIONS_DIR = Path.home() / "Echanges" / "transcriptions"
WHISPER_MODEL = "small"  # options: tiny, base, small, medium, large-v3


def find_ffmpeg() -> str:
    return shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"


def extract_audio(mov_path: Path, wav_path: Path) -> None:
    """Extract audio from .mov to WAV 16kHz mono using ffmpeg."""
    print(f"[1/2] Extracting audio from {mov_path.name}...")
    result = subprocess.run(
        [find_ffmpeg(), "-y", "-i", str(mov_path),
         "-ar", "16000", "-ac", "1", "-f", "wav", str(wav_path)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{result.stderr}")


def transcribe(wav_path: Path) -> tuple[str, float]:
    """Transcribe WAV file with faster-whisper. Returns (transcript, duration_seconds)."""
    print(f"[2/2] Transcribing with faster-whisper ({WHISPER_MODEL})...")
    model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(wav_path), beam_size=5)
    parts = []
    duration = 0.0
    for seg in segments:
        parts.append(seg.text.strip())
        duration = seg.end
    return " ".join(parts), duration


def format_duration(seconds: float) -> str:
    mins = int(seconds) // 60
    secs = int(seconds) % 60
    return f"{mins}m{secs:02d}s"


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: process_recording.py <recording.mov>")
        sys.exit(1)

    mov_path = Path(sys.argv[1]).resolve()
    if not mov_path.exists():
        print(f"Error: file not found: {mov_path}")
        sys.exit(1)

    mtime = mov_path.stat().st_mtime
    date_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
    stem = mov_path.stem
    out_filename = f"{stem}.txt" if stem.startswith(date_str) else f"{date_str}_{stem}.txt"
    out_path = TRANSCRIPTIONS_DIR / out_filename

    TRANSCRIPTIONS_DIR.mkdir(parents=True, exist_ok=True)

    if out_path.exists():
        print(f"Already processed: {out_path}")
        sys.exit(0)

    print(f"\nProcessing: {mov_path.name}")
    print(f"Output:     {out_path}\n")

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = Path(tmp.name)

    try:
        extract_audio(mov_path, wav_path)
        transcript, duration = transcribe(wav_path)
    finally:
        wav_path.unlink(missing_ok=True)

    output = f"""RECORDING: {stem}
DATE: {date_str}
DURATION: {format_duration(duration)}

{'=' * 60}
TRANSCRIPT
{'=' * 60}

{transcript}
"""
    out_path.write_text(output, encoding="utf-8")
    print(f"\nDone. Saved to: {out_path}")


if __name__ == "__main__":
    main()
