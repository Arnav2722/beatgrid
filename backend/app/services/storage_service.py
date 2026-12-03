import os
import uuid
from app.config import settings


def save_upload(content: bytes, extension: str) -> tuple[str, str]:
    """Save raw bytes to the upload directory. Returns (stored_filename, full_path)."""
    stored_name = f"{uuid.uuid4().hex}{extension}"
    full_path = os.path.join(settings.upload_dir, stored_name)
    with open(full_path, "wb") as f:
        f.write(content)
    return stored_name, full_path


def delete_file(path: str) -> None:
    """Delete a file if it exists."""
    try:
        if os.path.exists(path):
            os.remove(path)
    except OSError:
        pass
