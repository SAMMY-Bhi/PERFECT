import pytest
from engine.audio_utils import normalize_reference_audio

def test_audio_normalization_rejects_missing_reference(tmp_path):
    with pytest.raises(FileNotFoundError):
        normalize_reference_audio(str(tmp_path / "missing.mp3"), str(tmp_path / "normalized.wav"))
