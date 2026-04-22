# Deploy Guide

## Recommended path
Use **Railway + Volume** first.

## Why
This app stores data in SQLite.
SQLite needs persistent storage.
Without a persistent volume/disk, redeploys can wipe local database files.

## Railway
1. Push this project to GitHub.
2. Create a new Railway project from the GitHub repo.
3. Add a **Volume**.
4. Mount the volume at `/data`.
5. Deploy.
6. Open the generated URL.

Environment behavior:
- `DATA_DIR=/data` is already set in the Dockerfile.
- DB file will be created at `/data/hall_analyzer.db`.

## Render
1. Push to GitHub.
2. Create a Web Service from the repo.
3. Use `render.yaml`.
4. Attach a persistent disk at `/var/data`.
5. Deploy.

Environment behavior:
- `DATA_DIR=/var/data` is set in `render.yaml`.
- DB file will be created at `/var/data/hall_analyzer.db`.

## Important
- SQLite is okay for early-stage/internal use.
- For bigger scale, move to PostgreSQL later.
