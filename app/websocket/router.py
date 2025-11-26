from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Optional
import logging
import json

from app.websocket.manager import ConnectionManager

logger = logging.getLogger(__name__)
router = APIRouter()

# Singleton ConnectionManager instance
manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    WebSocket endpoint for real-time messaging.
    
    Connection URL: ws://localhost:8000/ws?token=<jwt_token>
    
    Flow:
    1. Client connects with JWT token
    2. Server validates token and extracts user_id
    3. Server registers connection in ConnectionManager
    4. Server listens for incoming messages
    5. On disconnect, cleanup connection
    
    References:
    - WebSocket routes: https://fastapi.tiangolo.com/advanced/websockets/
    - Query parameters: https://fastapi.tiangolo.com/tutorial/query-params/
    """
    
    # TODO: Validate JWT token and extract user_id
    # For now, use the token parameter as user_id for testing
    user_id = int(token) if token else "anonymous"
    logger.info(f"WebSocket connection attempt from user_id: {user_id}")
    
    await manager.connect(user_id, websocket)
    
    try:
        await websocket.send_json({"type": "connection", "message": "Connected successfully"})
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            msg_type = message.get("type")
            
            if msg_type == "message":
                # Send message to recipient
                recipient_id = message.get("to")
                if recipient_id:
                    await manager.send_personal_message(data, recipient_id)
                    # Confirm to sender
                    await websocket.send_json({"type": "sent", "status": "delivered"})
                else:
                    await websocket.send_json({"type": "error", "message": "Missing 'to' field"})
            
            elif msg_type == "broadcast":
                # Broadcast to all connected users
                await manager.broadcast(data)
            
            else:
                # Echo unknown message types
                await websocket.send_text(f"Echo: {data}")
            # await websocket.broadcast(f"Broadcast: {data}")
            
    except WebSocketDisconnect:
        # References:
        # - WebSocketDisconnect: https://fastapi.tiangolo.com/advanced/websockets/#disconnections-and-multiple-clients
        await manager.disconnect(user_id)
        logger.info(f"User {user_id} disconnected")

    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {e}")
        await manager.disconnect(user_id)
