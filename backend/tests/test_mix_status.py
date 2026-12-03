"""Debug: test get mix status directly."""
import json
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models.mix import Mix
from app.models.song import Song
import tempfile, os

@pytest.fixture
def db_engine_mix():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    from app.models import user, song, mix  # noqa
    engine = create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    try: os.unlink(path)
    except: pass

def test_get_mix_status(db_engine_mix):
    Session = sessionmaker(bind=db_engine_mix)
    db = Session()

    # Create a mix with known song_order
    mix = Mix(
        mix_name="Test Mix",
        mixing_style="smooth",
        song_order=json.dumps([1, 2, 3]),
        status="done",
        progress=100,
        output_format="wav",
        duration=120.0,
    )
    db.add(mix)
    db.commit()
    db.refresh(mix)
    mix_id = mix.id

    def override():
        try: yield db
        finally: pass

    app.dependency_overrides[get_db] = override

    client = TestClient(app)
    res = client.get(f"/api/mixes/{mix_id}")
    app.dependency_overrides.clear()
    db.close()

    print("Status:", res.status_code)
    print("Body:", res.text)
    assert res.status_code == 200
