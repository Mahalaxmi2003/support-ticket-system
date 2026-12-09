"""Business logic for creating, updating and reporting on support tickets."""
import re

PRIORITIES = ("LOW", "MEDIUM", "HIGH")
STATUSES = ("OPEN", "IN_PROGRESS", "RESOLVED", "CLOSED")

# Allowed status changes, so a ticket follows a real support workflow.
ALLOWED_TRANSITIONS = {
    "OPEN": {"IN_PROGRESS", "CLOSED"},
    "IN_PROGRESS": {"RESOLVED", "OPEN"},
    "RESOLVED": {"CLOSED", "OPEN"},  # reopen if the customer says it is not fixed
    "CLOSED": set(),
}

EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")


class TicketError(Exception):
    """Raised when a ticket request is invalid."""


class TicketService:
    def __init__(self, conn, placeholder="?"):
        self.conn = conn
        self.ph = placeholder

    # ---------- create ----------
    def create_ticket(self, customer_name, email, title, description="", priority="MEDIUM"):
        priority = priority.upper()
        if not customer_name or not customer_name.strip():
            raise TicketError("Customer name is required")
        if not EMAIL_PATTERN.match(email or ""):
            raise TicketError(f"Invalid email: {email}")
        if not title or not title.strip():
            raise TicketError("Title is required")
        if priority not in PRIORITIES:
            raise TicketError(f"Priority must be one of {PRIORITIES}")

        p = self.ph
        cur = self.conn.cursor()
        cur.execute(
            f"INSERT INTO tickets (customer_name, email, title, description, priority) "
            f"VALUES ({p}, {p}, {p}, {p}, {p})",
            (customer_name.strip(), email.strip(), title.strip(), description, priority),
        )
        self.conn.commit()
        return cur.lastrowid

    # ---------- read ----------
    def get_ticket(self, ticket_id):
        cur = self.conn.cursor()
        cur.execute(
            f"SELECT id, customer_name, email, title, priority, status FROM tickets WHERE id = {self.ph}",
            (ticket_id,),
        )
        row = cur.fetchone()
        if row is None:
            raise TicketError(f"Ticket {ticket_id} not found")
        keys = ("id", "customer_name", "email", "title", "priority", "status")
        return dict(zip(keys, row))

    def list_unresolved(self):
        """Open and in-progress tickets, HIGH priority first, oldest first."""
        cur = self.conn.cursor()
        cur.execute(
            "SELECT id, title, priority, status FROM tickets "
            "WHERE status IN ('OPEN', 'IN_PROGRESS') "
            "ORDER BY CASE priority WHEN 'HIGH' THEN 1 WHEN 'MEDIUM' THEN 2 ELSE 3 END, created_at, id"
        )
        return [dict(zip(("id", "title", "priority", "status"), r)) for r in cur.fetchall()]

    def count_by_status(self):
        cur = self.conn.cursor()
        cur.execute("SELECT status, COUNT(*) FROM tickets GROUP BY status")
        return {status: total for status, total in cur.fetchall()}

    # ---------- update ----------
    def update_status(self, ticket_id, new_status):
        new_status = new_status.upper()
        if new_status not in STATUSES:
            raise TicketError(f"Status must be one of {STATUSES}")
        current = self.get_ticket(ticket_id)["status"]
        if new_status not in ALLOWED_TRANSITIONS[current]:
            raise TicketError(f"Cannot move ticket from {current} to {new_status}")

        cur = self.conn.cursor()
        cur.execute(
            f"UPDATE tickets SET status = {self.ph}, updated_at = CURRENT_TIMESTAMP WHERE id = {self.ph}",
            (new_status, ticket_id),
        )
        self.conn.commit()
        return new_status
