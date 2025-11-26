from fastapi import WebSocket, Depends
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages active WebSocket connections for real-time messaging.
    
    In production with multiple servers, this works with Redis pub/sub:
    - Each server maintains its own ConnectionManager (in-memory)
    - Redis pub/sub routes messages between servers
    - If User A is on Server 1 and User B is on Server 2, 
      Server 1 publishes to Redis, Server 2 receives and delivers
    
    References:
    - FastAPI WebSockets: https://fastapi.tiangolo.com/advanced/websockets/
    - WebSocket Manager Pattern: https://www.starlette.io/websockets/
    """
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, user_id: str, websocket: WebSocket):
        """
        Register a new WebSocket connection for a user.
        
        Args:
            user_id: Unique user identifier
            websocket: FastAPI WebSocket instance
        
        References:
        - WebSocket.accept(): https://fastapi.tiangolo.com/advanced/websockets/#awaiting-for-messages-and-sending-messages
        - Connection handling: https://www.starlette.io/websockets/#accepting-connections
        """
        await websocket.accept()
        self.active_connections[user_id] = websocket
        logger.info(f"User {user_id} connected")

    async def disconnect(self, user_id: str):
        """
        Remove a user's WebSocket connection.
        
        Args:
            user_id: User to disconnect
        
        References:
        - Disconnect handling: https://fastapi.tiangolo.com/advanced/websockets/#disconnections-and-multiple-clients
        - WebSocketDisconnect: https://www.starlette.io/websockets/#websocketdisconnect
        """
        if user_id in self.active_connections:
            del self.active_connections[user_id]
            logger.info(f"User {user_id} disconnected")

    async def send_personal_message(self, message: str, user_id: str):
        """
        Send a message to a specific user if they're connected to THIS server.
        
        Args:
            message: JSON string to send
            user_id: Target user
        
        References:
        - WebSocket.send_text(): https://fastapi.tiangolo.com/advanced/websockets/#sending-and-receiving-messages
        - Error handling: https://www.starlette.io/websockets/#sending-data
        """
        if user_id in self.active_connections:
            try:
                websocket = self.active_connections[user_id]
                await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Error sending message to user {user_id}: {e}")
        else:
            logger.warning(f"User {user_id} not connected to this server")

    async def broadcast(self, message: str):
        """
        Send a message to all connected users on THIS server.
        Useful for system announcements.
        
        Args:
            message: JSON string to broadcast
        
        References:
        - Broadcasting pattern: https://fastapi.tiangolo.com/advanced/websockets/#handling-disconnections-and-multiple-clients
        - Async iteration: https://docs.python.org/3/library/asyncio-task.html#asyncio.gather
        """
        for websocket in self.active_connections.values():
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting message: {e}")

    def is_connected(self, user_id: str) -> bool:
        """
        Check if a user is connected to THIS server.
        
        """
        # TODO: Return True if user_id in active_connections
        return user_id in self.active_connections
