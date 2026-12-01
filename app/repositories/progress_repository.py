"""Penyimpanan progres package secara lokal menggunakan JSON."""

import json
import os
import re
import tempfile
from pathlib import Path

from app.core.certificate_gate import get_certificate_status


class ProgressRepository:
    def __init__(self, base_dir=None):
        if base_dir is None:
            local_app_data = os.environ.get("LOCALAPPDATA")
            if not local_app_data:
                local_app_data = str(Path.home() / "AppData" / "Local")
            base_dir = Path(local_app_data) / "GameAnak" / "packages"
        self.base_dir = Path(base_dir)

    def _progress_path(self, package_id):
        package_id = str(package_id)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", package_id):
            raise ValueError("package_id hanya boleh berisi huruf, angka, '_' atau '-'.")
        return self.base_dir / package_id / "progress.json"

    def load(self, package_id):
        path = self._progress_path(package_id)
        if not path.exists():
            return {
                "package_id": str(package_id),
                "total_activities": 8,
                "confirmed_activities": [],
            }

        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        confirmed = data.get("confirmed_activities", [])
        if not isinstance(confirmed, list):
            raise ValueError(f"Format progress tidak valid: {path}")

        return {
            "package_id": str(package_id),
            "total_activities": 8,
            "confirmed_activities": list(dict.fromkeys(str(item) for item in confirmed if item)),
        }

    def confirm_activity(self, package_id, activity_id):
        if not activity_id:
            raise ValueError("activity_id wajib diisi.")

        data = self.load(package_id)
        activity_id = str(activity_id)
        if activity_id not in data["confirmed_activities"]:
            data["confirmed_activities"].append(activity_id)
        self.save(package_id, data)
        return self.get_status(package_id)

    def unconfirm_activity(self, package_id, activity_id):
        data = self.load(package_id)
        activity_id = str(activity_id)
        data["confirmed_activities"] = [
            item for item in data["confirmed_activities"] if item != activity_id
        ]
        self.save(package_id, data)
        return self.get_status(package_id)

    def get_status(self, package_id):
        data = self.load(package_id)
        return get_certificate_status(data["confirmed_activities"], data["total_activities"])

    def save(self, package_id, data):
        path = self._progress_path(package_id)
        path.parent.mkdir(parents=True, exist_ok=True)

        payload = {
            "package_id": str(package_id),
            "total_activities": 8,
            "confirmed_activities": list(dict.fromkeys(
                str(item) for item in data.get("confirmed_activities", []) if item
            )),
        }

        # Atomic replace mencegah progress.json rusak jika aplikasi berhenti
        # ketika sedang menulis file.
        fd, temp_name = tempfile.mkstemp(prefix="progress_", suffix=".tmp", dir=path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                json.dump(payload, file, ensure_ascii=False, indent=2)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp_name, path)
        finally:
            if os.path.exists(temp_name):
                os.remove(temp_name)
