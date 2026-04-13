from pathlib import Path
from config import SAVE_DIR

try:
    import zenkit  # type: ignore
    ZENKIT_AVAILABLE = True
except Exception:
    ZENKIT_AVAILABLE = False


class SaveReader:
    def __init__(self, save_dir: str = SAVE_DIR):
        self.save_dir = Path(save_dir)

    def latest_save(self):
        if not self.save_dir.exists():
            return None

        files = list(self.save_dir.rglob("*"))
        files = [f for f in files if f.is_file()]
        if not files:
            return None

        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        return files[0]

    def inspect_latest_save(self):
        latest = self.latest_save()
        if not latest:
            return {"ok": False, "reason": "no_save_found"}

        result = {
            "ok": True,
            "path": str(latest),
            "zenkit": ZENKIT_AVAILABLE,
        }

        if not ZENKIT_AVAILABLE:
            result["note"] = "zenkit niedostępny - tylko listing plików"
            return result
        result["note"] = "zenkit dostępny, ale parser save API do dopięcia"
        return result