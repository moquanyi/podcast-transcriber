"""Speaker diarization - assign speaker labels to transcript segments.

Uses a simple energy-based approach combined with segment timing gaps
to identify speaker turns. For production use, consider integrating
pyannote.audio or a similar dedicated diarization model.
"""

from dataclasses import dataclass


@dataclass
class DiarizedSegment:
    start: float
    end: float
    text: str
    speaker: str


def assign_speakers(
    segments: list[dict],
    num_speakers: int = 2,
    min_gap_for_turn: float = 1.5,
) -> list[DiarizedSegment]:
    """Assign speaker labels to transcription segments based on timing gaps.

    Heuristic: a gap longer than `min_gap_for_turn` seconds between segments
    indicates a speaker change. This works well for conversational podcasts
    where speakers take turns.

    Args:
        segments: List of dicts with 'start', 'end', 'text' keys.
        num_speakers: Expected number of speakers (2-4).
        min_gap_for_turn: Minimum gap in seconds to trigger a speaker change.

    Returns:
        List of DiarizedSegment with speaker labels assigned.
    """
    if not 2 <= num_speakers <= 4:
        raise ValueError("num_speakers must be between 2 and 4")

    if not segments:
        return []

    result = []
    current_speaker_idx = 0

    for i, seg in enumerate(segments):
        if i > 0:
            gap = seg["start"] - segments[i - 1]["end"]
            if gap >= min_gap_for_turn:
                current_speaker_idx = (current_speaker_idx + 1) % num_speakers

        result.append(
            DiarizedSegment(
                start=seg["start"],
                end=seg["end"],
                text=seg["text"],
                speaker=f"Speaker {current_speaker_idx + 1}",
            )
        )

    return result


def merge_consecutive_segments(segments: list[DiarizedSegment]) -> list[DiarizedSegment]:
    """Merge consecutive segments from the same speaker into one.

    This produces cleaner output by combining adjacent segments
    that belong to the same speaker.
    """
    if not segments:
        return []

    merged = [segments[0]]

    for seg in segments[1:]:
        if seg.speaker == merged[-1].speaker:
            merged[-1] = DiarizedSegment(
                start=merged[-1].start,
                end=seg.end,
                text=f"{merged[-1].text} {seg.text}",
                speaker=seg.speaker,
            )
        else:
            merged.append(seg)

    return merged


def format_transcript(segments: list[DiarizedSegment]) -> str:
    """Format diarized segments into a readable transcript string."""
    lines = []
    for seg in segments:
        timestamp = _format_time(seg.start)
        lines.append(f"[{timestamp}] {seg.speaker}: {seg.text}")
    return "\n\n".join(lines)


def _format_time(seconds: float) -> str:
    """Convert seconds to HH:MM:SS format."""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"
