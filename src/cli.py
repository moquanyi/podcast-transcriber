"""Command-line interface for podcast transcriber."""

import argparse
import sys
from pathlib import Path

from src.transcriber import transcribe_audio, SUPPORTED_FORMATS
from src.diarization import (
    assign_speakers,
    merge_consecutive_segments,
    format_transcript,
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Transcribe podcast audio with speaker identification.",
    )
    parser.add_argument(
        "audio_file",
        help=f"Path to audio file ({', '.join(SUPPORTED_FORMATS)})",
    )
    parser.add_argument(
        "-n",
        "--num-speakers",
        type=int,
        default=2,
        choices=[2, 3, 4],
        help="Number of speakers in the podcast (default: 2)",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Output file path (default: print to stdout)",
    )
    parser.add_argument(
        "--api-key",
        help="OpenAI API key (default: uses OPENAI_API_KEY env var)",
    )
    parser.add_argument(
        "--gap-threshold",
        type=float,
        default=1.5,
        help="Min gap in seconds to detect speaker change (default: 1.5)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    print(f"Transcribing: {args.audio_file}")
    print(f"Speakers: {args.num_speakers}")

    try:
        result = transcribe_audio(args.audio_file, api_key=args.api_key)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Transcription failed: {e}", file=sys.stderr)
        return 1

    segments = assign_speakers(
        result["segments"],
        num_speakers=args.num_speakers,
        min_gap_for_turn=args.gap_threshold,
    )
    merged = merge_consecutive_segments(segments)
    transcript = format_transcript(merged)

    if args.output:
        output_path = Path(args.output)
        output_path.write_text(transcript, encoding="utf-8")
        print(f"Transcript saved to: {args.output}")
    else:
        print("\n--- Transcript ---\n")
        print(transcript)

    return 0


if __name__ == "__main__":
    sys.exit(main())
