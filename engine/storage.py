"""Deliver outputs to the user's download link or Dropbox."""
import os
from pathlib import Path

def deliver_file(local_path, destination="Download to phone", dropbox_folder="/PERFECT"):
    path = Path(local_path)
    if not path.is_file():
        raise FileNotFoundError("Generated output file is missing.")
    if destination == "Download to phone":
        return str(path.resolve()), "Ready. Tap the file above to download it to your phone."
    token = os.getenv("DROPBOX_ACCESS_TOKEN")
    if not token:
        raise RuntimeError("Dropbox token is not configured. Add DROPBOX_ACCESS_TOKEN in Kaggle, or choose Download to phone.")
    try:
        import dropbox
        from dropbox.files import WriteMode
        folder = "/" + (dropbox_folder or "PERFECT").strip("/")
        client = dropbox.Dropbox(token)
        try:
            client.files_get_metadata(folder)
        except dropbox.exceptions.ApiError:
            try:
                client.files_create_folder_v2(folder, autorename=False)
            except dropbox.exceptions.ApiError:
                pass
        remote_path = f"{folder}/{path.name}"
        with path.open("rb") as stream:
            client.files_upload(stream.read(), remote_path, mode=WriteMode.overwrite, mute=True)
        path.unlink(missing_ok=True)
        return None, f"Uploaded successfully to Dropbox: {remote_path}"
    except Exception as exc:
        raise RuntimeError(f"Dropbox upload failed: {exc}") from exc
