"""Tests for speaker diarization module."""

import pytest

from src.diarization import (
    DiarizedSegment,
    assign_speakers,
    merge_consecutive_segments,
    format_transcript,
    _format_time,
)


class TestAssignSpeakers:
    def test_empty_segments(self):
        assert assign_speakers([], num_speakers=2) == []

    def test_single_segment(self):
        segments = [{"start": 0.0, "end": 5.0, "text": "Hello"}]
        result = assign_speakers(segments)
        assert len(result) == 1
        assert result[0].speaker == "Speaker 1"
        assert result[0].text == "Hello"

    def test_speaker_change_on_gap(self):
        segments = [
            {"start": 0.0, "end": 3.0, "text": "First speaker"},
            {"start": 5.0, "end": 8.0, "text": "Second speaker"},  # gap = 2.0s
        ]
        result = assign_speakers(segments, num_speakers=2, min_gap_for_turn=1.5)
        assert result[0].speaker == "Speaker 1"
        assert result[1].speaker == "Speaker 2"

    def test_no_change_on_small_gap(self):
        segments = [
            {"start": 0.0, "end": 3.0, "text": "Still me"},
            {"start": 3.5, "end": 6.0, "text": "Still me too"},  # gap = 0.5s
        ]
        result = assign_speakers(segments, num_speakers=2, min_gap_for_turn=1.5)
        assert result[0].speaker == "Speaker 1"
        assert result[1].speaker == "Speaker 1"

    def test_three_speakers_cycle(self):
        segments = [
            {"start": 0.0, "end": 2.0, "text": "A"},
            {"start": 4.0, "end": 6.0, "text": "B"},   # gap=2.0
            {"start": 8.0, "end": 10.0, "text": "C"},  # gap=2.0
            {"start": 12.0, "end": 14.0, "text": "D"},  # gap=2.0, wraps to Speaker 1
        ]
        result = assign_speakers(segments, num_speakers=3, min_gap_for_turn=1.5)
        assert result[0].speaker == "Speaker 1"
        assert result[1].speaker == "Speaker 2"
        assert result[2].speaker == "Speaker 3"
        assert result[3].speaker == "Speaker 1"

    def test_invalid_num_speakers(self):
        with pytest.raises(ValueError, match="num_speakers must be between 2 and 4"):
            assign_speakers([], num_speakers=5)

        with pytest.raises(ValueError, match="num_speakers must be between 2 and 4"):
            assign_speakers([], num_speakers=1)


class TestMergeConsecutiveSegments:
    def test_empty(self):
        assert merge_consecutive_segments([]) == []

    def test_merge_same_speaker(self):
        segments = [
            DiarizedSegment(0.0, 3.0, "Hello", "Speaker 1"),
            DiarizedSegment(3.0, 6.0, "World", "Speaker 1"),
        ]
        result = merge_consecutive_segments(segments)
        assert len(result) == 1
        assert result[0].text == "Hello World"
        assert result[0].start == 0.0
        assert result[0].end == 6.0

    def test_no_merge_different_speakers(self):
        segments = [
            DiarizedSegment(0.0, 3.0, "Hello", "Speaker 1"),
            DiarizedSegment(3.0, 6.0, "Hi", "Speaker 2"),
        ]
        result = merge_consecutive_segments(segments)
        assert len(result) == 2

    def test_mixed_merge(self):
        segments = [
            DiarizedSegment(0.0, 2.0, "A", "Speaker 1"),
            DiarizedSegment(2.0, 4.0, "B", "Speaker 1"),
            DiarizedSegment(5.0, 7.0, "C", "Speaker 2"),
            DiarizedSegment(7.0, 9.0, "D", "Speaker 2"),
            DiarizedSegment(10.0, 12.0, "E", "Speaker 1"),
        ]
        result = merge_consecutive_segments(segments)
        assert len(result) == 3
        assert result[0].text == "A B"
        assert result[1].text == "C D"
        assert result[2].text == "E"


class TestFormatTranscript:
    def test_basic_format(self):
        segments = [
            DiarizedSegment(0.0, 5.0, "Hello everyone", "Speaker 1"),
            DiarizedSegment(6.0, 10.0, "Welcome to the show", "Speaker 2"),
        ]
        output = format_transcript(segments)
        assert "[00:00:00] Speaker 1: Hello everyone" in output
        assert "[00:00:06] Speaker 2: Welcome to the show" in output


class TestFormatTime:
    def test_zero(self):
        assert _format_time(0) == "00:00:00"

    def test_seconds(self):
        assert _format_time(45) == "00:00:45"

    def test_minutes(self):
        assert _format_time(125) == "00:02:05"

    def test_hours(self):
        assert _format_time(3661) == "01:01:01"
