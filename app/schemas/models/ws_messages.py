from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class WebSocketMessage(BaseModel):
    """
    Base WebSocket message schema.
    
    References:
    - Pydantic models: https://docs.pydantic.dev/latest/concepts/models/
    - Literal types: https://docs.python.org/3/library/typing.html#typing.Literal
    """
    type: Literal["message", "typing", "read_receipt", "presence"]
    timestamp: datetime


class ChatMessage(WebSocketMessage):
    """
    Chat message sent between users.
    
    Example:
    {
        "type": "message",
        "conversation_id": "uuid-here",
        "content": "Hello!",
        "timestamp": "2024-01-01T12:00:00Z"
    }
    
    References:
    - Model inheritance: https://docs.pydantic.dev/latest/concepts/models/#model-inheritance
    - Field types: https://docs.pydantic.dev/latest/concepts/fields/
    """
    type: Literal["message"] = "message"
    conversation_id: str
    content: str
    # TODO: Add more fields as needed (reply_to, attachments, etc.)


class TypingIndicator(WebSocketMessage):
    """
    Typing indicator for real-time feedback.
    
    Example:
    {
        "type": "typing",
        "conversation_id": "uuid-here",
        "is_typing": true,
        "timestamp": "2024-01-01T12:00:00Z"
    }
    
    References:
    - Boolean fields: https://docs.pydantic.dev/latest/concepts/types/
    - Real-time patterns: https://fastapi.tiangolo.com/advanced/websockets/#handling-disconnections-and-multiple-clients
    """
    type: Literal["typing"] = "typing"
    conversation_id: str
    is_typing: bool


class ReadReceipt(WebSocketMessage):
    """
    Read receipt for message status updates.
    
    Example:
    {
        "type": "read_receipt",
        "message_id": "uuid-here",
        "timestamp": "2024-01-01T12:00:00Z"
    }
    
    References:
    - UUID handling: https://docs.pydantic.dev/latest/concepts/types/#standard-library-types
    - Message patterns: https://fastapi.tiangolo.com/advanced/websockets/
    """
    type: Literal["read_receipt"] = "read_receipt"
    message_id: str


class PresenceUpdate(WebSocketMessage):
    """
    User presence status (online/offline/away).
    
    Example:
    {
        "type": "presence",
        "status": "online",
        "timestamp": "2024-01-01T12:00:00Z"
    }
    
    References:
    - Literal unions: https://docs.python.org/3/library/typing.html#typing.Literal
    - Enum alternatives: https://docs.pydantic.dev/latest/concepts/types/#enums-and-choices
    """
    type: Literal["presence"] = "presence"
    status: Literal["online", "offline", "away"]
