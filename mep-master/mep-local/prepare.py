#!/usr/bin/env python3
"""Create local credentials once. Never rotate keys underneath persisted data."""
import base64
import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
import uuid

os.umask(0o077)
base = Path(__file__).resolve().parent
target = base / "secrets"
if target.exists():
    expected = ("bootstrap.json", "postgres_password", "jwt_publickey", "jwt_encrypted_privatekey", "gateway.crt", "gateway.key")
    if not all((target / name).is_file() for name in expected):
        raise SystemExit("Incomplete secrets directory; restore it from backup before continuing.")
    print("Existing secrets preserved.")
    raise SystemExit(0)

with tempfile.TemporaryDirectory(prefix=".prepare-", dir=base) as temporary:
    stage = Path(temporary)
    values = {"root_key": secrets.token_hex(128), "auth_root_key": secrets.token_hex(128),
              "tls_password": "Aa1" + secrets.token_hex(6),
              "jwt_password": "Aa1" + secrets.token_hex(6),
              "db_password": "Aa1" + secrets.token_hex(6), "app_id": str(uuid.uuid4()),
              "ak": base64.b64encode(secrets.token_bytes(15)).decode(),
              "sk": base64.b64encode(secrets.token_bytes(48)).decode()}
    (stage / "bootstrap.json").write_text(json.dumps(values, indent=2) + "\n")
    (stage / "postgres_password").write_text(values["db_password"])
    password_file = stage / "jwt-password"
    password_file.write_text(values["jwt_password"])
    subprocess.run(["openssl", "genrsa", "-traditional", "-aes256", "-passout",
                    f"file:{password_file}", "-out", str(stage / "jwt_encrypted_privatekey"), "2048"], check=True)
    subprocess.run(["openssl", "rsa", "-in", str(stage / "jwt_encrypted_privatekey"),
                    "-passin", f"file:{password_file}", "-pubout", "-out", str(stage / "jwt_publickey")],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    password_file.unlink()
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                    "-keyout", str(stage / "gateway.key"), "-out", str(stage / "gateway.crt"),
                    "-days", "365", "-subj", "/CN=edgegallery-local",
                    "-addext", "subjectAltName=DNS:localhost,DNS:edgegallery,IP:127.0.0.1"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # Bind-mounted Compose secrets retain host permissions. Parent directory is 0700;
    # files need read access for UID 166 inside the container.
    for path in stage.iterdir():
        path.chmod(0o444)
    stage.rename(target)
print("Created mep-local/secrets (keep this directory with backups of the volumes).")
