# MEC Hello App (local MEP test)

A tiny Python HTTP app for testing service registration and discovery against the local MEP stack. It runs as a standalone container attached to the MEP Compose network; the standalone Compose run is separate from MECM. To test AppLCM deployment on Minikube, build the CSAR described in [csar/README.md](csar/README.md).

## Routes

- `GET /` — plain-text running message.
- `GET /health` — JSON health response.
- `GET /api/hello` — JSON greeting with UTC timestamp.
- `POST /api/echo` — returns submitted JSON under `received`.

## Start

First start the MEP stack from `../mep-master/mep-local`:

```bash
cd ../mep-master/mep-local
docker compose up -d --build
```

Then start this app:

```bash
cd ../mec-apps
docker --config ../mep-master/mep-local/.docker-cli compose up -d --build
```

The app is available to the host at `http://127.0.0.1:18081` and to MEP containers at `http://mec-hello-app:8080`. This Compose file expects the default network from `../mep-master/mep-local/compose.yaml`: `mep-local_mep`.

Check it from the host:

```bash
curl http://127.0.0.1:18081/health
curl http://127.0.0.1:18081/api/hello
```

See [POSTMAN-GUIDE.md](POSTMAN-GUIDE.md) for the step-by-step A03 → A02 → P02 → P04 test and cleanup. The corresponding collection scripts and checklist live in `../mep-master/mep-local/postman` and `../mep-master/mep-local/API-TEST-CHECKLIST.md`.

Stop only this app with `docker --config ../mep-master/mep-local/.docker-cli compose down` from this directory. Delete the service registration separately using P06 before stopping it.
