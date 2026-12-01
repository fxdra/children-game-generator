"""Penyimpanan metadata paket aktivitas GameAnak berbasis JSON."""
from __future__ import annotations

import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class PackagesRepository:
    def __init__(self, base_dir: str | Path | None = None):
        if base_dir is None:
            local_app_data = os.environ.get("LOCALAPPDATA")
            if not local_app_data:
                local_app_data = str(Path.home() / "AppData" / "Local")
            base_dir = Path(local_app_data) / "GameAnak" / "packages"
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _validate_id(package_id: str) -> str:
        package_id = str(package_id)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", package_id):
            raise ValueError("package_id tidak valid.")
        return package_id

    def _package_path(self, package_id: str) -> Path:
        return self.base_dir / self._validate_id(package_id) / "package.json"

    @staticmethod
    def _write_json(path: Path, payload: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(
            prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent)
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, ensure_ascii=False, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, path)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)

    def create(self, title: str, child_name: str, activities: list[dict]) -> dict:
        title = str(title).strip()
        child_name = str(child_name).strip()
        if not title:
            raise ValueError("Nama paket wajib diisi.")
        if not child_name:
            raise ValueError("Nama anak wajib diisi.")
        if len(activities) != 8:
            raise ValueError("Satu paket harus berisi tepat 8 aktivitas.")

        activity_ids = [str(item.get("id", "")) for item in activities]
        if any(not item_id for item_id in activity_ids):
            raise ValueError("Semua aktivitas harus memiliki ID.")
        if len(set(activity_ids)) != 8:
            raise ValueError("Aktivitas dalam paket tidak boleh duplikat.")

        package_id = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S") + "_" + os.urandom(3).hex()
        package = {
            "package_id": package_id,
            "title": title,
            "child_name": child_name,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "total_activities": 8,
            "activities": [
                {
                    "id": str(item["id"]),
                    "title": str(item.get("title") or "Aktivitas tanpa judul"),
                    "category": str(item.get("category") or ""),
                    "activity_type": str(item.get("activity_type") or ""),
                }
                for item in activities
            ],
        }
        self._write_json(self._package_path(package_id), package)
        return package

    def get(self, package_id: str) -> dict | None:
        path = self._package_path(package_id)
        if not path.exists():
            return None
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        if data.get("total_activities") != 8 or len(data.get("activities", [])) != 8:
            raise ValueError(f"Struktur paket tidak valid: {path}")
        return data

    def list_packages(self) -> list[dict]:
        packages = []
        for path in self.base_dir.glob("*/package.json"):
            with path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
            if data.get("total_activities") == 8 and len(data.get("activities", [])) == 8:
                packages.append(data)
        return sorted(packages, key=lambda item: item.get("created_at", ""), reverse=True)
