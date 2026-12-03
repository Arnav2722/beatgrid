import os
import pytest

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


def _fixture(name: str) -> str:
    return os.path.join(FIXTURES_DIR, name)


def test_upload_valid_wav(client):
    wav_path = _fixture("test_120bpm.wav")
    if not os.path.exists(wav_path):
        pytest.skip("Fixture not generated — run tests/generate_fixtures.py first")
    with open(wav_path, "rb") as f:
        response = client.post(
            "/api/songs/upload",
            files=[("files", ("test_120bpm.wav", f, "audio/wav"))],
        )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["original_filename"] == "test_120bpm.wav"


def test_upload_invalid_extension(client):
    response = client.post(
        "/api/songs/upload",
        files=[("files", ("test.txt", b"not audio", "text/plain"))],
    )
    assert response.status_code == 422


def test_upload_too_many_files(client):
    dummy = ("files", ("a.wav", b"data", "audio/wav"))
    response = client.post(
        "/api/songs/upload",
        files=[dummy, dummy, dummy, dummy],  # 4 files
    )
    assert response.status_code == 422


def test_upload_no_files(client):
    response = client.post("/api/songs/upload", files=[])
    assert response.status_code in (422, 400)
