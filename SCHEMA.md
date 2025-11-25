# Database Schema Documentation

## Entity Relationship Diagram

```
User (1) ──< (N) Client
User (1) ──< (N) ChatroomMember >──< (N) Chatroom
User (1) ──< (N) Message
Chatroom (1) ──< (N) Message
Message (1) ──< (N) Message (replies)
```

## Tables

### users
Primary table for user accounts (Firebase Auth integration)
- **PK**: `firebase_uid` (Firebase UID)
- **Unique**: `email`, `phone_number`
- **Indexes**: email, phone_number

### clients
Multi-device support - tracks each device/session per user
- **PK**: `id` (UUID/device ID)
- **FK**: `user_id` → users.firebase_uid
- **Types**: web, mobile_ios, mobile_android, desktop
- **Indexes**: user_id

### chatrooms
Container for conversations (direct or group)
- **PK**: `id` (UUID)
- **Types**: direct (1-on-1), group (N users)
- **Indexes**: chatroom_type, created_at

### chatroom_members
Join table linking users to chatrooms
- **Composite PK**: (chatroom_id, user_id)
- **FK**: chatroom_id → chatrooms.id, user_id → users.firebase_uid
- **Features**: read receipts (last_read_at), admin status, mute
- **Indexes**: user_id

### messages
Message content and metadata
- **PK**: `id` (UUID)
- **FK**: chatroom_id → chatrooms.id, sender_id → users.firebase_uid
- **Types**: text, image, video, audio, file
- **Status**: sent, delivered, read, failed
- **Indexes**: chatroom_id, sender_id, created_at, (chatroom_id, created_at)

## Key Design Decisions

### 1. Firebase UID as Primary Key
- Users table uses Firebase UID directly (no auto-increment)
- Simplifies auth integration (no user lookup needed)
- Trade-off: Slightly larger foreign keys vs simpler architecture

### 2. Chatroom Model
- Single table for both direct and group chats
- `chatroom_type` enum distinguishes behavior
- Group-specific fields (name, avatar) nullable for direct chats

### 3. Message Partitioning (Future)
- Current: Single messages table with composite index
- Scale: Partition by created_at (monthly/quarterly) when reaching 100M+ messages
- Index strategy optimized for chatroom timeline queries

### 4. Multi-Device Support
- Clients table tracks each device separately
- Enables per-device push notifications
- Supports "last active" per device for presence

### 5. Read Receipts
- `last_read_at` in chatroom_members (per-user, per-chatroom)
- Messages have `read_at` for individual message tracking
- Supports both "unread count" and "message read by X users"

## Indexes Strategy

**High-frequency queries:**
- Get messages for chatroom: `(chatroom_id, created_at)` composite
- Get user's chatrooms: `chatroom_members.user_id`
- User lookup: `users.email`, `users.phone_number`

**Future optimization:**
- Add partial indexes for unread messages
- Consider GIN index for full-text search on message content
