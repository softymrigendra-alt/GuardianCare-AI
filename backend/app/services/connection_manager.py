import json

from fastapi import WebSocket


class ConnectionManager:
    """Tracks active dashboard WebSocket clients and broadcasts JSON events."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, payload: dict) -> None:
        message = json.dumps(payload)
        for connection in list(self.active_connections):
            try:
                await connection.send_text(message)
            except RuntimeError:
                self.disconnect(connection)


connection_manager = ConnectionManager()
