from typing import Dict

from starlette.websockets import WebSocket


class WebsocketManager:
    CONNECTION_SUCCESSFUL = "Connection successful"
    CONNECTION_EXISTING = "Connection existing"
    MESSAGE_AVAILABLE = "Messages available"
    EXPIRED_TOKEN = "Token is expired"
    INVALID_TOKEN = "Token is invalid"

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        await websocket.send_text(WebsocketManager.CONNECTION_SUCCESSFUL)
        exist: WebSocket = self.active_connections.get(client_id)
        if exist:
            # reject new user with the same ID already exist
            await websocket.send_text(WebsocketManager.CONNECTION_EXISTING)
            await websocket.close()
        else:
            self.active_connections[client_id] = websocket

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            self.active_connections.pop(client_id).close()

    async def notify_all(self, message: str):
        for connection in self.active_connections.values():
            await connection.send_text(message)

    async def notify_client_by_id(self, client_id: str, message: str):
        websocket = self.active_connections.get(client_id)
        if websocket is not None:
            await websocket.send_text(message)


websocket_manager = WebsocketManager()
