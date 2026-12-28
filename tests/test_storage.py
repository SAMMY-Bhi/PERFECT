from engine.storage import deliver_file

def test_download_delivery_returns_existing_file(tmp_path):
    result = tmp_path / "output.wav"
    result.write_bytes(b"test-audio")
    delivered, message = deliver_file(str(result), "Download to phone")
    assert delivered == str(result.resolve())
    assert "download" in message.lower()
