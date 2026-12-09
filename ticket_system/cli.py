"""Command-line interface.

Examples:
    python -m ticket_system.cli create --name "Ravi" --email ravi@example.com --title "Login fails" --priority HIGH
    python -m ticket_system.cli list
    python -m ticket_system.cli status 1 IN_PROGRESS
    python -m ticket_system.cli report
"""
import argparse
import sys

from .db import get_connection
from .service import TicketError, TicketService


def main(argv=None):
    parser = argparse.ArgumentParser(description="Customer support ticket manager")
    sub = parser.add_subparsers(dest="command", required=True)

    create = sub.add_parser("create", help="Create a new ticket")
    create.add_argument("--name", required=True)
    create.add_argument("--email", required=True)
    create.add_argument("--title", required=True)
    create.add_argument("--description", default="")
    create.add_argument("--priority", default="MEDIUM")

    sub.add_parser("list", help="List unresolved tickets")

    status = sub.add_parser("status", help="Change a ticket's status")
    status.add_argument("ticket_id", type=int)
    status.add_argument("new_status")

    sub.add_parser("report", help="Show ticket count by status")

    args = parser.parse_args(argv)
    conn, ph = get_connection()
    service = TicketService(conn, ph)

    try:
        if args.command == "create":
            ticket_id = service.create_ticket(args.name, args.email, args.title, args.description, args.priority)
            print(f"Created ticket #{ticket_id}")
        elif args.command == "list":
            tickets = service.list_unresolved()
            if not tickets:
                print("No unresolved tickets")
            for t in tickets:
                print(f"#{t['id']:<4} [{t['priority']:<6}] {t['status']:<12} {t['title']}")
        elif args.command == "status":
            service.update_status(args.ticket_id, args.new_status)
            print(f"Ticket #{args.ticket_id} is now {args.new_status.upper()}")
        elif args.command == "report":
            for st, total in service.count_by_status().items():
                print(f"{st:<12} {total}")
    except TicketError as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
