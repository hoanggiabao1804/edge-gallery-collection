#!/usr/bin/env python3
"""Create stable local credentials and RSA keys; never edit upstream source."""
from pathlib import Path
import hashlib
import os
import secrets
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LOCAL = HERE / ".local"
ENV = HERE / ".env"
SEED_HASH = "45709693f38464c0c0fbf525ec7a740ddf63e28ef39e56836601dc43b00ed20c86713bbcd73bb215"

LOCAL.mkdir(mode=0o700, exist_ok=True)
LOCAL.chmod(0o700)
if not ENV.exists():
    values = {
        "USER_MGMT_DB_PASSWORD": "Um" + secrets.token_hex(16),
        "USER_MGMT_ADMIN_PASSWORD": "Um!" + secrets.token_urlsafe(20),
        "OAUTH_MECM_CLIENT_SECRET": secrets.token_urlsafe(32),
        "JWT_ENCRYPT_PASSWORD": secrets.token_urlsafe(32),
        "USER_MGMT_PORT": "38067",
        "SC_PORT": "38100",
        "USER_MGMT_UID": str(os.getuid()),
        "USER_MGMT_GID": str(os.getgid()),
    }
    ENV.write_text("".join(f"{key}={value}\n" for key, value in values.items()))
    ENV.chmod(0o600)
else:
    values = dict(line.split("=", 1) for line in ENV.read_text().splitlines()
                  if line and not line.startswith("#") and "=" in line)
    for key in ("USER_MGMT_DB_PASSWORD", "USER_MGMT_ADMIN_PASSWORD",
                "OAUTH_MECM_CLIENT_SECRET", "JWT_ENCRYPT_PASSWORD"):
        if not values.get(key):
            raise SystemExit(f"Missing {key} in {ENV}")

private = LOCAL / "private.pem"
public = LOCAL / "public.pem"
encrypted = LOCAL / "encrypted-private.pem"
if not all(path.exists() for path in (private, public, encrypted)):
    if any(path.exists() for path in (private, public, encrypted)):
        raise SystemExit("Incomplete RSA key set; restore missing files before retrying")
    subprocess.run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048",
                    "-out", str(private)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    private.chmod(0o600)
    subprocess.run(["openssl", "pkey", "-in", str(private), "-pubout", "-out", str(public)], check=True)
    subprocess.run(["openssl", "pkcs8", "-topk8", "-v1", "PBE-SHA1-3DES",
                    "-in", str(private), "-out", str(encrypted),
                    "-passout", "env:JWT_ENCRYPT_PASSWORD"], check=True,
                   env={**os.environ, "JWT_ENCRYPT_PASSWORD": values["JWT_ENCRYPT_PASSWORD"]})
    public.chmod(0o600)
    encrypted.chmod(0o600)

seed_file = LOCAL / "usermgmtdb-data.sql"
if not seed_file.exists():
    upstream = (ROOT / "src/main/resources/usermgmtdb-data.sql").read_text()
    if upstream.count(SEED_HASH) != 1:
        raise SystemExit("Unexpected upstream admin seed; inspect before bootstrap")
    salt = secrets.token_bytes(8)
    digest = hashlib.pbkdf2_hmac("sha256", values["USER_MGMT_ADMIN_PASSWORD"].encode(),
                                salt, 185000, dklen=32)
    seed_file.write_text(upstream.replace(SEED_HASH, (salt + digest).hex()))
    seed_file.chmod(0o600)

print("Local User Management files ready. Credentials are in .env (mode 0600).")
