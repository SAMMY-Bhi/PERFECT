import pytest
from engine.voice import clone_authorized_voice

def test_voice_clone_requires_consent(tmp_path):
    with pytest.raises(PermissionError):
        clone_authorized_voice("Hello", None, "Reference words", str(tmp_path / "out.wav"), consent=False)

def test_voice_clone_requires_reference_file(tmp_path):
    with pytest.raises(ValueError):
        clone_authorized_voice("Hello", str(tmp_path / "missing.wav"), "Reference words", str(tmp_path / "out.wav"), consent=True)

def test_voice_clone_rejects_empty_text(tmp_path):
    with pytest.raises(ValueError):
        clone_authorized_voice(" ", None, "Reference words", str(tmp_path / "out.wav"), consent=False)
