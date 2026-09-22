#!/usr/bin/env python3
"""Audit the release wheels and write a machine-readable receipt."""

from __future__ import annotations

import base64
import csv
from email.parser import BytesParser
from email.policy import default
import hashlib
import io
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SOURCE = ROOT / "src"
OUTPUT = ROOT / "receipts" / "wheel-inspection.json"

EXPECTED = {
    "astroid": {
        "version": "4.4.0.dev0+league.2",
        "wheel": "astroid-4.4.0.dev0+league.2-py3-none-any.whl",
        "entry_points": None,
        "package_data": [],
    },
    "pylint": {
        "version": "4.1.0.dev0+league.2",
        "wheel": "pylint-4.1.0.dev0+league.2-py3-none-any.whl",
        "entry_points": (
            "[console_scripts]\n"
            "pylint = pylint._console:_run_pylint_console\n"
            "pylint-config = pylint:_run_pylint_config\n"
            "pyreverse = pylint:run_pyreverse\n"
            "symilar = pylint:run_symilar\n"
        ),
        "package_data": ["pylint/py.typed", "pylint/testutils/testing_pylintrc"],
    },
}


def sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def record_hash(payload: bytes) -> str:
    encoded = base64.urlsafe_b64encode(hashlib.sha256(payload).digest()).decode()
    return "sha256=" + encoded.rstrip("=")


def source_python_files(project: str) -> dict[str, bytes]:
    package = SOURCE / project / project
    return {
        path.relative_to(SOURCE / project).as_posix(): path.read_bytes()
        for path in sorted(package.rglob("*.py"))
        if "__pycache__" not in path.parts
    }


def audit_wheel(path: Path) -> dict[str, object]:
    with zipfile.ZipFile(path) as archive:
        corrupt = archive.testzip()
        assert corrupt is None, f"corrupt member in {path.name}: {corrupt}"
        names = archive.namelist()
        dist_infos = {name.split("/", 1)[0] for name in names if ".dist-info/" in name}
        assert len(dist_infos) == 1, (path, dist_infos)
        dist_info = dist_infos.pop()
        metadata_bytes = archive.read(f"{dist_info}/METADATA")
        metadata = BytesParser(policy=default).parsebytes(metadata_bytes)
        project = metadata["Name"]
        expected = EXPECTED[project]
        assert path.name == expected["wheel"], (path.name, expected["wheel"])
        assert metadata["Version"] == expected["version"], metadata["Version"]
        assert metadata["Requires-Python"] == ">=3.10.0", metadata["Requires-Python"]

        entry_path = f"{dist_info}/entry_points.txt"
        entry_points = archive.read(entry_path).decode() if entry_path in names else None
        assert entry_points == expected["entry_points"], (entry_points, expected["entry_points"])

        requires_dist = metadata.get_all("Requires-Dist", [])
        if project == "pylint":
            assert "astroid==4.4.0.dev0+league.2" in requires_dist, requires_dist

        record_path = f"{dist_info}/RECORD"
        record_rows = list(csv.reader(io.StringIO(archive.read(record_path).decode())))
        record = {row[0]: row[1:] for row in record_rows}
        assert set(record) == set(names), (set(names) - set(record), set(record) - set(names))
        for name in names:
            hash_field, size_field = record[name]
            if name == record_path:
                assert hash_field == size_field == ""
                continue
            payload = archive.read(name)
            assert hash_field == record_hash(payload), (name, hash_field)
            assert size_field == str(len(payload)), (name, size_field, len(payload))

        expected_python = source_python_files(project)
        wheel_python = {name: archive.read(name) for name in names if name.startswith(project + "/") and name.endswith(".py")}
        assert set(wheel_python) == set(expected_python), (
            sorted(set(expected_python) - set(wheel_python)),
            sorted(set(wheel_python) - set(expected_python)),
        )
        differing = [name for name in expected_python if wheel_python[name] != expected_python[name]]
        assert not differing, differing

        for package_data in expected["package_data"]:
            assert package_data in names, package_data
            assert archive.read(package_data) == (SOURCE / project / package_data).read_bytes()

        extension_docs = sorted(name for name in names if name.startswith("pylint/extensions/") and name.endswith(".rst"))
        assert not extension_docs, extension_docs
        wheel_metadata = archive.read(f"{dist_info}/WHEEL").decode()
        assert "Root-Is-Purelib: true" in wheel_metadata
        assert "Tag: py3-none-any" in wheel_metadata

        return {
            "filename": path.name,
            "size_bytes": path.stat().st_size,
            "sha256": sha256(path.read_bytes()),
            "zip_integrity": "ok",
            "record_hashes_and_sizes": "ok",
            "name": project,
            "version": metadata["Version"],
            "requires_python": metadata["Requires-Python"],
            "requires_dist": requires_dist,
            "entry_points": entry_points,
            "member_count": len(names),
            "uncompressed_bytes": sum(info.file_size for info in archive.infolist()),
            "source_python_files": len(expected_python),
            "source_python_identity": "exact",
            "package_data": expected["package_data"],
            "upstream_extension_rst_in_wheel": extension_docs,
            "wheel_metadata": wheel_metadata,
        }


def main() -> None:
    wheels = sorted(DIST.glob("*.whl"))
    assert [path.name for path in wheels] == sorted(item["wheel"] for item in EXPECTED.values())
    result = {
        "status": "pass",
        "source_date_epoch": 1704067200,
        "wheels": [audit_wheel(path) for path in wheels],
        "checks": {
            "expected_wheel_set": True,
            "zip_integrity": True,
            "record_integrity": True,
            "metadata_versions": True,
            "python_source_identity": True,
            "pylint_entry_points": True,
            "pylint_package_data": True,
            "pylint_exact_astroid_dependency": True,
        },
    }
    OUTPUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for wheel in result["wheels"]:
        print(
            f"{wheel['filename']}: {wheel['size_bytes']} bytes, sha256={wheel['sha256']}, "
            f"{wheel['member_count']} members, source identity exact"
        )
    print(f"receipt: {OUTPUT}")


if __name__ == "__main__":
    main()
