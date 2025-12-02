from sqlalchemy import String, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, timezone
from typing import List
from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    # Firebase UID as primary key (also used for JWT auth user IDs)
    firebase_uid: Mapped[str] = mapped_column(String(128), primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))  # Null for Firebase users
    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone_number: Mapped[str | None] = mapped_column(String(20), unique=True, index=True)
    avatar_url: Mapped[str | None] = mapped_column(String(512))
    status_message: Mapped[str | None] = mapped_column(String(255))
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Relationships
    clients: Mapped[List["Client"]] = relationship("Client", back_populates="user", cascade="all, delete-orphan")
    chatroom_memberships: Mapped[List["ChatroomMember"]] = relationship("ChatroomMember", back_populates="user", cascade="all, delete-orphan")
    sent_messages: Mapped[List["Message"]] = relationship("Message", back_populates="sender", cascade="all, delete-orphan")
