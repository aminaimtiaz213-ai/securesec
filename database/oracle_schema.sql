-- Oracle Database Schema for CyberSec Management Platform
-- Run as DBA or user with CREATE TABLE privileges

-- Roles
CREATE TABLE roles (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR2(50) NOT NULL UNIQUE,
    description VARCHAR2(255)
);

-- Users
CREATE TABLE users (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email VARCHAR2(255) NOT NULL UNIQUE,
    username VARCHAR2(100) NOT NULL UNIQUE,
    password_hash VARCHAR2(255) NOT NULL,
    full_name VARCHAR2(200),
    is_active NUMBER(1) DEFAULT 1,
    mfa_enabled NUMBER(1) DEFAULT 0,
    mfa_secret VARCHAR2(64),
    reset_token VARCHAR2(500),
    security_score NUMBER DEFAULT 50,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE user_roles (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role_id NUMBER NOT NULL REFERENCES roles(id) ON DELETE CASCADE
);

CREATE TABLE user_sessions (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_jti VARCHAR2(100) NOT NULL UNIQUE,
    ip_address VARCHAR2(45),
    user_agent VARCHAR2(500),
    is_active NUMBER(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL
);

-- Password Vault
CREATE TABLE password_vault (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR2(200) NOT NULL,
    username VARCHAR2(200),
    encrypted_password CLOB NOT NULL,
    url VARCHAR2(500),
    category VARCHAR2(100),
    strength_score NUMBER DEFAULT 0,
    strength_label VARCHAR2(20),
    expires_at TIMESTAMP,
    notes CLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE password_history (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    vault_id NUMBER NOT NULL REFERENCES password_vault(id) ON DELETE CASCADE,
    encrypted_password CLOB NOT NULL,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- File Vault
CREATE TABLE file_vault (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    original_filename VARCHAR2(255) NOT NULL,
    stored_filename VARCHAR2(255) NOT NULL,
    file_type VARCHAR2(20) NOT NULL,
    file_size NUMBER NOT NULL,
    encryption_nonce VARCHAR2(100) NOT NULL,
    activity_log CLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE file_hashes (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    file_id NUMBER NOT NULL REFERENCES file_vault(id) ON DELETE CASCADE,
    sha256_hash VARCHAR2(64) NOT NULL,
    verified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Chat & Phishing
CREATE TABLE chat_history (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR2(20) NOT NULL,
    message CLOB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE phishing_reports (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    input_type VARCHAR2(20) NOT NULL,
    content CLOB NOT NULL,
    risk_score NUMBER NOT NULL,
    risk_level VARCHAR2(20) NOT NULL,
    findings CLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analytics & Audit
CREATE TABLE login_logs (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER REFERENCES users(id) ON DELETE SET NULL,
    email VARCHAR2(255) NOT NULL,
    success NUMBER(1) DEFAULT 0,
    ip_address VARCHAR2(45),
    user_agent VARCHAR2(500),
    risk_score NUMBER DEFAULT 0,
    risk_flags VARCHAR2(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE audit_logs (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id NUMBER REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR2(100) NOT NULL,
    resource_type VARCHAR2(50) NOT NULL,
    resource_id VARCHAR2(50),
    details CLOB,
    ip_address VARCHAR2(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Incidents
CREATE TABLE incidents (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title VARCHAR2(200) NOT NULL,
    description CLOB NOT NULL,
    severity VARCHAR2(20) NOT NULL,
    status VARCHAR2(30) DEFAULT 'Open',
    reported_by NUMBER NOT NULL REFERENCES users(id),
    assigned_to NUMBER REFERENCES users(id),
    resolution_notes CLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

-- Security Awareness
CREATE TABLE quizzes (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title VARCHAR2(200) NOT NULL,
    description CLOB,
    questions_json CLOB NOT NULL,
    module_type VARCHAR2(50) DEFAULT 'general',
    is_active NUMBER(1) DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE quiz_results (
    id NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    quiz_id NUMBER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    user_id NUMBER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    score NUMBER NOT NULL,
    total_questions NUMBER NOT NULL,
    answers_json CLOB,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_password_vault_user ON password_vault(user_id);
CREATE INDEX idx_audit_action ON audit_logs(action);
CREATE INDEX idx_login_logs_email ON login_logs(email);

COMMIT;
