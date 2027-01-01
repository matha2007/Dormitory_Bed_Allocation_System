-- Dormitory Bed Allocation System - table definitions
-- The database already exists. Run this file inside it.
-- If you created the tables earlier with a different design, drop them first
-- (allocation_history, bed_requests, beds, users) and then run this file.

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS beds (
    id INT AUTO_INCREMENT PRIMARY KEY,
    bed_number VARCHAR(50) NOT NULL,
    room_number VARCHAR(50) NOT NULL,
    floor VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS bed_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resident_id INT NOT NULL,
    bed_id INT NOT NULL,
    request_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL,
    request_reason TEXT NULL,
    allocation_date DATE NULL,
    completion_date DATE NULL,
    FOREIGN KEY (resident_id) REFERENCES users(id),
    FOREIGN KEY (bed_id) REFERENCES beds(id)
);
CREATE TABLE IF NOT EXISTS allocation_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resident_id INT NOT NULL,
    bed_id INT NOT NULL,
    allocation_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL,
    FOREIGN KEY (resident_id) REFERENCES users(id),
    FOREIGN KEY (bed_id) REFERENCES beds(id)
);

-- Task 4: resident ID for registered residents (run this line only once)
ALTER TABLE users ADD COLUMN resident_id VARCHAR(50) NULL;

-- Default accounts (safe to re-run: existing emails are updated)
INSERT INTO users (name, email, password, role)
VALUES
('Admin', 'admin@example.com', 'admin123', 'Hostel Warden'),
('End User', 'end_user@example.com', 'user123', 'Resident')
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    password = VALUES(password),
    role = VALUES(role);

