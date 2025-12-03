# Incident Reporter CLI (Phase 3 Project)

## Requirements
- Python 3.8+ (3.11 recommended)
- pipenv (optional, recommended)

## Setup with pipenv
1. Install pipenv (if you haven't):
   pip install pipenv

2. Install dependencies:
   pipenv install

3. Activate shell (optional):
   pipenv shell

## Seed DB
Run:
   python seed.py

This will create `Pulsestream.db` and insert seed data.

## Run CLI
   python cli.py

Follow the menu to list/create users, locations, incidents, and comments.

## Files
- `models.py` : ORM models with SQLAlchemy
- `db.py` : engine and session helpers
- `seed.py` : seed data
- `cli.py` : interactive CLI
- `schema.sql` : raw SQL schema
