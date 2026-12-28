import pytest
from engine.voice import generate_basic_voice
def test_empty_text_rejected(tmp_path):
 with pytest.raises(ValueError): generate_basic_voice(" ",str(tmp_path/"x.wav"))
