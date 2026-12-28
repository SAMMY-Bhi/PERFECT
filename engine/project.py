"""Project manifests and safe project folders."""
import json, re
from datetime import datetime, timezone
from pathlib import Path
from config import OUTPUT_DIR

PROJECTS_DIR = OUTPUT_DIR / "projects"
PROJECTS_DIR.mkdir(parents=True, exist_ok=True)

def safe_name(value: str) -> str:
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", (value or "untitled").strip()).strip("_")
    return (name or "untitled")[:64]

def create_project(name: str, topic: str = "") -> str:
    folder = PROJECTS_DIR / safe_name(name)
    folder.mkdir(parents=True, exist_ok=True)
    manifest = folder / "project.json"
    if not manifest.exists():
        manifest.write_text(json.dumps({
            "name": folder.name, "topic": topic, "created_at": datetime.now(timezone.utc).isoformat(),
            "scenes": [], "voiceover": None, "final_video": None
        }, indent=2), encoding="utf-8")
    return str(folder)

def load_project(folder: str) -> dict:
    path = Path(folder) / "project.json"
    if not path.is_file():
        raise FileNotFoundError("Project manifest not found.")
    return json.loads(path.read_text(encoding="utf-8"))

def save_project(folder: str, data: dict) -> str:
    path = Path(folder) / "project.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(path)
