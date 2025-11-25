from sqlalchemy import String, DateTime, Boolean, Enum as SQLEnum, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from enum import Enum
from typing import List
from app.db.base import Base


class ChatroomType(str, Enum):
    DIRECT = "direct"  # 1-on-1 chat
    GROUP = "group"    # Group chat


class Chatroom(Base):
    __tablename__ = "chatrooms"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)  # UUID
    chatroom_type: Mapped[ChatroomType] = mapped_column(SQLEnum(ChatroomType), nullable=False, index=True)
    
    # Group chat fields (null for direct messages)
    name: Mapped[str | None] = mapped_column(String(100))
    avatar_url: Mapped[str | None] = mapped_column(String(512))
    description: Mapped[str | None] = mapped_column(String(500))
    
    created_by: Mapped[str | None] = mapped_column(String(128))  # Firebase UID of creator
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    members: Mapped[List["ChatroomMember"]] = relationship("ChatroomMember", back_populates="chatroom", cascade="all, delete-orphan")
    messages: Mapped[List["Message"]] = relationship("Message", back_populates="chatroom", cascade="all, delete-orphan")


class ChatroomMember(Base):
    __tablename__ = "chatroom_members"

    chatroom_id: Mapped[str] = mapped_column(String(128), ForeignKey("chatrooms.id", ondelete="CASCADE"), primary_key=True)
    user_id: Mapped[str] = mapped_column(String(128), ForeignKey("users.firebase_uid", ondelete="CASCADE"), primary_key=True, index=True)
    
    # Member metadata
    joined_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    last_read_at: Mapped[datetime | None] = mapped_column(DateTime)  # For read receipts
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # For group chats
    is_muted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    chatroom: Mapped["Chatroom"] = relationship("Chatroom", back_populates="members")
    user: Mapped["User"] = relationship("User", back_populates="chatroom_memberships")
