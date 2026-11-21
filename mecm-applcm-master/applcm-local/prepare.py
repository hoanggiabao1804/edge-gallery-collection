#!/usr/bin/env python3
"""Create local-only Compose secrets without modifying upstream source."""
from pathlib import Path
import secrets

here = Path(__file__).resolve().parent
env = here / '.env'
if not env.exists():
    password = 'Ap' + secrets.token_hex(5)
    env.write_text(f'APPLCM_DB_PASSWORD={password}\nLCM_PORT=38094\nRESOURCE_PORT=38098\n')
    env.chmod(0o600)
    print('Created .env (mode 0600)')
else:
    print('Keeping existing .env')
cert = here.parent.parent / 'mep-master/mep-local/secrets/gateway.crt'
if not cert.is_file():
    raise SystemExit(f'MEP gateway certificate missing: {cert}')
print('MEP gateway certificate present')
