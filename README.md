# Omate - Digital Guardian

Functional MVP for a real-time AI healthcare monitoring pipeline:

`Simulated Wearable Data -> WebSocket Streaming -> ML Inference -> RAG-lite Reasoning -> Alerts + Dashboard`

## Project Structure

```text
backend/
  app/
    api/                 FastAPI REST endpoints
    core/                Shared configuration
    db/                  SQLite setup, patient data, alert persistence
    ingestion/           Simulated wearable ECG, heart rate, glucose stream
    ml/                  Threshold + PyTorch anomaly detector
    reasoning/           In-memory clinical guideline retrieval and explanation
    services/            WebSocket manager and async monitoring worker
  requirements.txt
frontend/
  src/
    App.jsx              React dashboard, live vitals chart, alerts feed
    styles.css           Dashboard styling
  package.json
```

## Run Locally

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

If `8000` is already in use, run the backend on another port, for example `8001`, and set the matching frontend environment variables.

Backend endpoints:

- `GET http://localhost:8000/api/health`
- `GET http://localhost:8000/api/patients/P-1001`
- `GET http://localhost:8000/api/alerts`
- `WS ws://localhost:8000/ws/vitals`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

For a backend running on `8001`:

```bash
VITE_API_BASE=http://localhost:8001 VITE_WS_URL=ws://localhost:8001/ws/vitals npm run dev
```

## Example Test Scenario

The simulator emits a reading every 1.5 seconds.

- Normal heart rate and glucose stream starts immediately.
- Around tick 31, glucose is forced below `70 mg/dL`, triggering a hypoglycemia alert.
- Around tick 43, heart rate is forced above `125 bpm`, triggering an irregular heart-rate alert.
- Alerts are stored in `backend/omate.db` and pushed to the dashboard over WebSocket.

The reasoning layer retrieves mock clinical guidelines from an in-memory vector-like index and produces:

- Explanation
- Risk level: `low`, `medium`, or `critical`
- Suggested clinician action

## Notes

This is intentionally a prototype. It simulates cloud ingestion, vector DB, and LLM reasoning locally so the full system can run on a laptop without external services.
