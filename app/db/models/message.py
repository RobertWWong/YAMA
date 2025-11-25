from sqlalchemy import String, DateTime, ForeignKey, Enum as SQLEnum, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from enum import Enum
from app.db.base import Base


class MessageType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    FILE = "file"


class MessageStatus(str, Enum):
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (
        # Composite index for efficient chatroom message queries
        Index("idx_chatroom_created", "chatroom_id", "created_at"),
    )

    id: Mapped[str] = mapped_column(String(128), primary_key=True)  # UUID
    chatroom_id: Mapped[str] = mapped_column(String(128), ForeignKey("chatrooms.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_id: Mapped[str] = mapped_column(String(128), ForeignKey("users.firebase_uid", ondelete="CASCADE"), nullable=False, index=True)
    
    message_type: Mapped[MessageType] = mapped_column(SQLEnum(MessageType), nullable=False, default=MessageType.TEXT)
    content: Mapped[str | None] = mapped_column(Text)  # Text content or caption
    media_url: Mapped[str | None] = mapped_column(String(512))  # S3 URL for media
    media_size: Mapped[int | None] = mapped_column()  # File size in bytes
    
    # Reply/thread support
    reply_to_message_id: Mapped[str | None] = mapped_column(String(128), ForeignKey("messages.id", ondelete="SET NULL"))
    
    status: Mapped[MessageStatus] = mapped_column(SQLEnum(MessageStatus), nullable=False, default=MessageStatus.SENT)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime)
    read_at: Mapped[datetime | None] = mapped_column(DateTime)

    # Relationships
    chatroom: Mapped["Chatroom"] = relationship("Chatroom", back_populates="messages")
    sender: Mapped["User"] = relationship("User", back_populates="sent_messages")
