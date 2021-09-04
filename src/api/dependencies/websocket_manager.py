from asyncio import Queue
from typing import Dict

from starlette.websockets import WebSocket

CONNECTION_SUCCESSFUL = "Connection successful"
CONNECTION_EXISTING = "Connection existing"
MESSAGE_AVAILABLE = "Messages available"
EXPIRED_TOKEN = "Token is expired"
INVALID_TOKEN = "Token is invalid"
MISSING_TOKEN = "Token is missing from query parameters"
RECEIVED_NOTIFICATION = "Notification received"

CODE_EXPIRED_TOKEN = 4000
CODE_INVALID_TOKEN = 4001
CODE_MISSING_TOKEN = 4002

CODE_DUPLICATE_CONNECTION = 4100


class Client:
    websocket: WebSocket
    queue: Queue

    def __init__(self, websocket, queue):
        self.websocket = websocket
        self.queue = queue


class WebsocketManager:
    def __init__(self):
        self.active_connections: Dict[str, Client] = {}

    async def connect(self, websocket: WebSocket, client_id: str) -> bool:
        await websocket.accept()
        await websocket.send_text(CONNECTION_SUCCESSFUL)
        exist: Client = self.active_connections.get(client_id)
        if exist:
            # reject new user with the same ID already exist
            await websocket.send_text(CONNECTION_EXISTING)
            return False
        else:
            self.active_connections[client_id] = Client(websocket=websocket, queue=Queue())
            return True

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            self.active_connections.pop(client_id)

    async def notify_all(self, message: str):
        for client in self.active_connections.values():
            await client.websocket.send_text(message)

    async def notify_client_by_id(self, client_id: str, message: str):
        client = self.active_connections.get(client_id)
        if client is not None:
            await client.websocket.send_text(message)

    async def put_notif(self):
        for client in self.active_connections.values():
            await client.queue.put(MESSAGE_AVAILABLE)

    async def get_notif(self, client_id: str):
        client = self.active_connections.get(client_id)
        return await client.queue.get()


websocket_manager = WebsocketManager()
