import sqlite3

import pytest

from ticket_system.db import SQLITE_SCHEMA
from ticket_system.service import TicketError, TicketService


@pytest.fixture
def service():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SQLITE_SCHEMA)
    yield TicketService(conn, "?")
    conn.close()


def test_create_and_get_ticket(service):
    ticket_id = service.create_ticket("Ravi", "ravi@example.com", "Login fails", priority="high")
    ticket = service.get_ticket(ticket_id)
    assert ticket["title"] == "Login fails"
    assert ticket["priority"] == "HIGH"
    assert ticket["status"] == "OPEN"


@pytest.mark.parametrize(
    "name, email, title, priority",
    [
        ("", "a@b.com", "Issue", "LOW"),          # missing name
        ("Asha", "not-an-email", "Issue", "LOW"),  # bad email
        ("Asha", "a@b.com", "  ", "LOW"),         # blank title
        ("Asha", "a@b.com", "Issue", "URGENT"),   # unknown priority
    ],
)
def test_invalid_tickets_are_rejected(service, name, email, title, priority):
    with pytest.raises(TicketError):
        service.create_ticket(name, email, title, priority=priority)


def test_unresolved_list_puts_high_priority_first(service):
    low = service.create_ticket("A", "a@x.com", "Typo on page", priority="LOW")
    high = service.create_ticket("B", "b@x.com", "Payment failed", priority="HIGH")
    done = service.create_ticket("C", "c@x.com", "Old issue", priority="HIGH")
    service.update_status(done, "IN_PROGRESS")
    service.update_status(done, "RESOLVED")

    ids = [t["id"] for t in service.list_unresolved()]
    assert ids == [high, low]  # resolved ticket is excluded


def test_valid_status_workflow(service):
    tid = service.create_ticket("A", "a@x.com", "App crash")
    assert service.update_status(tid, "IN_PROGRESS") == "IN_PROGRESS"
    assert service.update_status(tid, "RESOLVED") == "RESOLVED"
    assert service.update_status(tid, "CLOSED") == "CLOSED"


def test_invalid_status_jump_is_blocked(service):
    tid = service.create_ticket("A", "a@x.com", "App crash")
    with pytest.raises(TicketError, match="Cannot move ticket from OPEN to RESOLVED"):
        service.update_status(tid, "RESOLVED")


def test_closed_ticket_cannot_change(service):
    tid = service.create_ticket("A", "a@x.com", "Spam")
    service.update_status(tid, "CLOSED")
    with pytest.raises(TicketError):
        service.update_status(tid, "OPEN")


def test_missing_ticket_raises_error(service):
    with pytest.raises(TicketError, match="not found"):
        service.get_ticket(999)


def test_count_by_status(service):
    a = service.create_ticket("A", "a@x.com", "One")
    service.create_ticket("B", "b@x.com", "Two")
    service.update_status(a, "IN_PROGRESS")
    assert service.count_by_status() == {"OPEN": 1, "IN_PROGRESS": 1}
