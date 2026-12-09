-- Customer Support Ticket Management System
-- Works on MySQL 8 and SQLite.

CREATE TABLE IF NOT EXISTS tickets (
    id            INTEGER PRIMARY KEY AUTO_INCREMENT,
    customer_name VARCHAR(100) NOT NULL,
    email         VARCHAR(150) NOT NULL,
    title         VARCHAR(200) NOT NULL,
    description   TEXT,
    priority      VARCHAR(10)  NOT NULL DEFAULT 'MEDIUM',  -- LOW, MEDIUM, HIGH
    status        VARCHAR(15)  NOT NULL DEFAULT 'OPEN',    -- OPEN, IN_PROGRESS, RESOLVED, CLOSED
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tickets_status ON tickets (status);
CREATE INDEX idx_tickets_priority ON tickets (priority);

-- Useful queries ---------------------------------------------------------

-- 1. All unresolved tickets, highest priority first
-- SELECT id, title, priority, status FROM tickets
-- WHERE status IN ('OPEN', 'IN_PROGRESS')
-- ORDER BY CASE priority WHEN 'HIGH' THEN 1 WHEN 'MEDIUM' THEN 2 ELSE 3 END, created_at;

-- 2. Number of tickets in each status
-- SELECT status, COUNT(*) AS total FROM tickets GROUP BY status;

-- 3. Customers with more than one open ticket
-- SELECT email, COUNT(*) AS open_tickets FROM tickets
-- WHERE status = 'OPEN' GROUP BY email HAVING COUNT(*) > 1;
