#!/usr/bin/env python3
"""Create local-only secrets and verify the MEP dependency."""
from pathlib import Path
import secrets

here = Path(__file__).resolve().parent
cert = here.parent.parent / 'mep-master/mep-local/secrets/gateway.crt'
if not cert.is_file():
    raise SystemExit(f'MEP public gateway certificate missing: {cert}')
env = here / '.env'
if not env.exists():
    env.write_text(f'APPRULEMGR_DB_PASSWORD=Ar{secrets.token_hex(5)}\nAPPRULEMGR_PORT=38096\n')
    env.chmod(0o600)
    print('Created .env with mode 0600')
else:
    print('Keeping existing .env')
print('MEP public gateway certificate present')
