# Customer Support Ticket Management System

A command-line application for logging, prioritising and resolving customer support tickets, built with **Python** and **SQL** (MySQL or SQLite).

It follows a real application-support workflow: a ticket is **logged**, **prioritised**, worked on, **resolved** and **closed**, and the status rules stop invalid jumps (for example, a ticket cannot go straight from OPEN to RESOLVED).

## Features
- Create tickets with validation (required fields, email format, allowed priority)
- List unresolved tickets with **HIGH priority first**, then oldest first
- Status workflow: `OPEN → IN_PROGRESS → RESOLVED → CLOSED`, with re-open support
- Report of ticket counts by status (`GROUP BY`)
- Runs on **SQLite** with zero setup, or on **MySQL** by setting environment variables
- 11 automated tests with **pytest**

## Tech Stack
Python 3 · SQL · MySQL / SQLite · pytest · argparse

## Project Structure
```
support-ticket-system/
├── schema.sql              # MySQL table, indexes and sample queries
├── ticket_system/
│   ├── db.py               # connection helper (MySQL or SQLite)
│   ├── service.py          # validation, status workflow, queries
│   └── cli.py              # command-line interface
└── tests/
    └── test_service.py     # pytest tests
```

## How to Run
```bash
pip install -r requirements.txt

python -m ticket_system.cli create --name "Ravi" --email ravi@example.com --title "Login fails" --priority HIGH
python -m ticket_system.cli create --name "Asha" --email asha@example.com --title "Typo on invoice" --priority LOW
python -m ticket_system.cli list
python -m ticket_system.cli status 1 IN_PROGRESS
python -m ticket_system.cli report
```

Sample output:
```
#1    [HIGH  ] OPEN         Login fails
#2    [LOW   ] OPEN         Typo on invoice
```

### Using MySQL
```bash
mysql -u root -p -e "CREATE DATABASE support_db"
mysql -u root -p support_db < schema.sql
export MYSQL_HOST=localhost MYSQL_USER=root MYSQL_PASSWORD=yourpassword MYSQL_DATABASE=support_db
python -m ticket_system.cli list
```

## Run Tests
```bash
pytest -v
```

## What I Learned
- Designing a table with status and priority fields, and adding indexes for frequent filters
- Writing SQL with `WHERE`, `ORDER BY CASE`, `GROUP BY` and `HAVING`
- Using parameterised queries to prevent SQL injection
- Modelling a workflow as allowed state transitions and testing the edge cases
