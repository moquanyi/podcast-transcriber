"""Podcast transcription using OpenAI Whisper API."""

import os
from pathlib import Path

from openai import OpenAI

SUPPORTED_FORMATS = {"mp3", "wav", "m4a"}
# Whisper API max file size is 25MB
MAX_FILE_SIZE = 25 * 1024 * 1024


def validate_audio_file(file_path: str) -> Path:
    """Validate that the audio file exists and is a supported format."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {file_path}")
    suffix = path.suffix.lstrip(".").lower()
    if suffix not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported format: .{suffix}. Supported: {', '.join(SUPPORTED_FORMATS)}"
        )
    return path


def split_audio(file_path: Path, chunk_duration_ms: int = 10 * 60 * 1000) -> list[Path]:
    """Split audio into chunks if it exceeds the max file size.

    Args:
        file_path: Path to the audio file.
        chunk_duration_ms: Duration of each chunk in milliseconds (default 10 min).

    Returns:
        List of paths to audio chunks (or original file if no split needed).
    """
    if file_path.stat().st_size <= MAX_FILE_SIZE:
        return [file_path]

    from pydub import AudioSegment

    audio = AudioSegment.from_file(str(file_path))
    chunks = []
    for i, start in enumerate(range(0, len(audio), chunk_duration_ms)):
        chunk = audio[start : start + chunk_duration_ms]
        chunk_path = file_path.parent / f"{file_path.stem}_chunk{i}{file_path.suffix}"
        chunk.export(str(chunk_path), format=file_path.suffix.lstrip("."))
        chunks.append(chunk_path)

    return chunks


def transcribe_audio(file_path: str, api_key: str | None = None) -> dict:
    """Transcribe an audio file using OpenAI Whisper API.

    Args:
        file_path: Path to the audio file (mp3, wav, or m4a).
        api_key: OpenAI API key. If None, uses OPENAI_API_KEY env var.

    Returns:
        Dict with 'segments' list, each containing 'start', 'end', 'text'.
    """
    path = validate_audio_file(file_path)
    client = OpenAI(api_key=api_key or os.environ.get("OPENAI_API_KEY"))

    chunks = split_audio(path)
    all_segments = []
    time_offset = 0.0

    for chunk_path in chunks:
        with open(chunk_path, "rb") as audio_file:
            response = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="verbose_json",
                timestamp_granularities=["segment"],
            )

        for segment in response.segments:
            all_segments.append(
                {
                    "start": segment.start + time_offset,
                    "end": segment.end + time_offset,
                    "text": segment.text.strip(),
                }
            )

        if all_segments:
            time_offset = all_segments[-1]["end"]

        # Clean up chunk files (but not the original)
        if chunk_path != path:
            chunk_path.unlink()

    return {"segments": all_segments}
