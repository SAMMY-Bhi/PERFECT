import pytest
from engine.video_generation import generate_video

def test_video_generation_rejects_empty_prompt(tmp_path):
    with pytest.raises(ValueError):
        generate_video(" ", str(tmp_path / "out.mp4"))
