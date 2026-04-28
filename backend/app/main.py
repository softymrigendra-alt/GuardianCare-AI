from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.db.database import init_db
from app.services.connection_manager import connection_manager
from app.services.monitoring_worker import monitoring_worker


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize SQLite and start the real-time monitoring loop."""
    init_db()
    await monitoring_worker.start()
    yield
    await monitoring_worker.stop()


app = FastAPI(title="Omate - Digital Guardian API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.websocket("/ws/vitals")
async def vitals_stream(websocket: WebSocket):
    """Push live wearable readings and anomaly alerts to connected dashboards."""
    await connection_manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)
