# NetPulse

NetPulse is a network-device inventory dashboard built with FastAPI, SQLite, React, TypeScript, and Vite.

## Requirements

- Python 3.10+
- Node.js and npm

## Run the backend

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/seed_devices.py
python -m uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive API documentation is at `http://127.0.0.1:8000/docs`.

The seed script inserts the 15 demo devices once. Re-running it skips matching records.

## Run the dashboard

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal (usually `http://localhost:5173`). The Vite development server proxies API requests to the backend on port 8000.

## Test and build

From the project root:

```bash
python -m pytest -q
```

Build the frontend:

```bash
cd frontend
npm run build
```

## API

- `GET /devices` — list devices; optional `status`, `device_type`, `search`, `limit`, and `offset` query parameters
- `POST /devices` — create a device
- `PUT` or `PATCH /devices/{device_id}` — update a device
- `GET /health` — health check
