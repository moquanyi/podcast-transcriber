"""Tests for CLI module."""

from src.cli import parse_args


class TestParseArgs:
    def test_basic_usage(self):
        args = parse_args(["podcast.mp3"])
        assert args.audio_file == "podcast.mp3"
        assert args.num_speakers == 2
        assert args.output is None
        assert args.api_key is None

    def test_all_options(self):
        args = parse_args([
            "episode.wav",
            "-n", "3",
            "-o", "output.txt",
            "--api-key", "sk-test",
            "--gap-threshold", "2.0",
        ])
        assert args.audio_file == "episode.wav"
        assert args.num_speakers == 3
        assert args.output == "output.txt"
        assert args.api_key == "sk-test"
        assert args.gap_threshold == 2.0

    def test_num_speakers_choices(self):
        for n in [2, 3, 4]:
            args = parse_args(["test.mp3", "-n", str(n)])
            assert args.num_speakers == n
