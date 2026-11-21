#!/usr/bin/env python3
"""Build the EdgeGallery local CSAR for mec-hello-app (Python stdlib only)."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
from pathlib import Path
import tarfile
import zipfile

SOURCE = Path(__file__).resolve().parent
APP = SOURCE.parent
FIXED_TIME = (2026, 11, 15, 0, 0, 0)


def add_zip_directory(archive: zipfile.ZipFile, name: str) -> None:
    info = zipfile.ZipInfo(name.rstrip("/") + "/", FIXED_TIME)
    info.create_system = 3
    info.external_attr = (0o40755 << 16) | 0x10
    archive.writestr(info, b"")


def add_zip_file(archive: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, FIXED_TIME)
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    archive.writestr(info, data)


def build_appd() -> bytes:
    result = io.BytesIO()
    with zipfile.ZipFile(result, "w") as archive:
        add_zip_directory(archive, "Definition/")
        add_zip_file(archive, "TOSCA_VNFD.meta", (SOURCE / "appd/TOSCA_VNFD.meta").read_bytes())
        add_zip_file(archive, "Definition/MainServiceTemplate.yaml",
                     (SOURCE / "appd/Definition/MainServiceTemplate.yaml").read_bytes())
    return result.getvalue()


def build_chart() -> bytes:
    result = io.BytesIO()
    with gzip.GzipFile(fileobj=result, mode="wb", filename="", mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w") as archive:
            chart = SOURCE / "chart/mec-hello-app"
            for path in sorted(p for p in chart.rglob("*") if p.is_file()):
                name = "mec-hello-app/" + path.relative_to(chart).as_posix()
                data = path.read_bytes()
                info = tarfile.TarInfo(name)
                info.size = len(data)
                info.mode = 0o644
                info.mtime = 0
                archive.addfile(info, io.BytesIO(data))
    return result.getvalue()


def build_csar(output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w") as archive:
        # AppLCM's extractor requires parent directory entries before nested files.
        for folder in ("TOSCA-Metadata/", "APPD/", "Image/", "Artifacts/",
                       "Artifacts/Deployment/", "Artifacts/Deployment/Charts/"):
            add_zip_directory(archive, folder)
        add_zip_file(archive, "mec-hello-app.mf", (SOURCE / "mec-hello-app.mf").read_bytes())
        add_zip_file(archive, "TOSCA-Metadata/TOSCA.meta", (SOURCE / "TOSCA.meta").read_bytes())
        add_zip_file(archive, "APPD/APPD.zip", build_appd())
        add_zip_file(archive, "Image/SwImageDesc.json", (SOURCE / "SwImageDesc.json").read_bytes())
        add_zip_file(archive, "Artifacts/Deployment/Charts/mec-hello-app.tgz", build_chart())
    with zipfile.ZipFile(output) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Corrupt CSAR entry: {bad}")
        with zipfile.ZipFile(io.BytesIO(archive.read("APPD/APPD.zip"))) as appd:
            if appd.testzip():
                raise ValueError("Corrupt APPD zip")
        with tarfile.open(fileobj=io.BytesIO(
            archive.read("Artifacts/Deployment/Charts/mec-hello-app.tgz")), mode="r:gz") as chart:
            names = {member.name for member in chart.getmembers()}
            required = {"mec-hello-app/Chart.yaml", "mec-hello-app/values.yaml",
                        "mec-hello-app/templates/deployment.yaml",
                        "mec-hello-app/templates/service.yaml"}
            if not required.issubset(names):
                raise ValueError(f"Incomplete Helm chart: {required - names}")
    print(f"CSAR: {output}")
    print(f"Size: {output.stat().st_size} bytes")
    print(f"SHA-256: {hashlib.sha256(output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=APP / "dist/mec-hello-app.csar")
    args = parser.parse_args()
    build_csar(args.output)
