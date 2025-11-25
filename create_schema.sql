-- YAMA Database Schema
-- PostgreSQL schema for messaging application

-- Users table (Firebase UID as primary key)
CREATE TABLE users (
    firebase_uid VARCHAR(128) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(20) UNIQUE,
    avatar_url VARCHAR(512),
    status_message VARCHAR(255),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    last_seen_at TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone_number);

-- Clients table (multi-device support)
CREATE TYPE client_type AS ENUM ('web', 'mobile_ios', 'mobile_android', 'desktop');

CREATE TABLE clients (
    id VARCHAR(128) PRIMARY KEY,
    user_id VARCHAR(128) NOT NULL REFERENCES users(firebase_uid) ON DELETE CASCADE,
    client_type client_type NOT NULL,
    device_name VARCHAR(100),
    push_token VARCHAR(512),
    last_active_at TIMESTAMP NOT NULL DEFAULT NOW(),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_clients_user_id ON clients(user_id);

-- Chatrooms table (direct and group chats)
CREATE TYPE chatroom_type AS ENUM ('direct', 'group');

CREATE TABLE chatrooms (
    id VARCHAR(128) PRIMARY KEY,
    chatroom_type chatroom_type NOT NULL,
    name VARCHAR(100),
    avatar_url VARCHAR(512),
    description VARCHAR(500),
    created_by VARCHAR(128),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_chatrooms_type ON chatrooms(chatroom_type);
CREATE INDEX idx_chatrooms_created_at ON chatrooms(created_at);

-- Chatroom members (join table)
CREATE TABLE chatroom_members (
    chatroom_id VARCHAR(128) NOT NULL REFERENCES chatrooms(id) ON DELETE CASCADE,
    user_id VARCHAR(128) NOT NULL REFERENCES users(firebase_uid) ON DELETE CASCADE,
    joined_at TIMESTAMP NOT NULL DEFAULT NOW(),
    last_read_at TIMESTAMP,
    is_admin BOOLEAN NOT NULL DEFAULT FALSE,
    is_muted BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (chatroom_id, user_id)
);

CREATE INDEX idx_chatroom_members_user_id ON chatroom_members(user_id);

-- Messages table
CREATE TYPE message_type AS ENUM ('text', 'image', 'video', 'audio', 'file');
CREATE TYPE message_status AS ENUM ('sent', 'delivered', 'read', 'failed');

CREATE TABLE messages (
    id VARCHAR(128) PRIMARY KEY,
    chatroom_id VARCHAR(128) NOT NULL REFERENCES chatrooms(id) ON DELETE CASCADE,
    sender_id VARCHAR(128) NOT NULL REFERENCES users(firebase_uid) ON DELETE CASCADE,
    message_type message_type NOT NULL DEFAULT 'text',
    content TEXT,
    media_url VARCHAR(512),
    media_size INTEGER,
    reply_to_message_id VARCHAR(128) REFERENCES messages(id) ON DELETE SET NULL,
    status message_status NOT NULL DEFAULT 'sent',
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
    delivered_at TIMESTAMP,
    read_at TIMESTAMP
);

CREATE INDEX idx_messages_chatroom_id ON messages(chatroom_id);
CREATE INDEX idx_messages_sender_id ON messages(sender_id);
CREATE INDEX idx_messages_created_at ON messages(created_at);
CREATE INDEX idx_messages_chatroom_created ON messages(chatroom_id, created_at);

-- Trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_chatrooms_updated_at BEFORE UPDATE ON chatrooms
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_messages_updated_at BEFORE UPDATE ON messages
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
