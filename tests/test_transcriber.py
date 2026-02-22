"""Tests for transcriber module."""

import pytest
from pathlib import Path

from src.transcriber import validate_audio_file, SUPPORTED_FORMATS


class TestValidateAudioFile:
    def test_file_not_found(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            validate_audio_file(str(tmp_path / "nonexistent.mp3"))

    def test_unsupported_format(self, tmp_path):
        bad_file = tmp_path / "audio.ogg"
        bad_file.write_text("fake")
        with pytest.raises(ValueError, match="Unsupported format"):
            validate_audio_file(str(bad_file))

    def test_supported_formats(self, tmp_path):
        for fmt in SUPPORTED_FORMATS:
            audio_file = tmp_path / f"test.{fmt}"
            audio_file.write_text("fake")
            result = validate_audio_file(str(audio_file))
            assert result == audio_file


class TestSupportedFormats:
    def test_contains_expected_formats(self):
        assert "mp3" in SUPPORTED_FORMATS
        assert "wav" in SUPPORTED_FORMATS
        assert "m4a" in SUPPORTED_FORMATS
