# OTT Content Aggregator API

A backend API built with FastAPI and PostgreSQL for discovering movies and TV shows across streaming platforms.

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy 2.0
- Pydantic
- Alembic
- Pytest

## Project Structure

```text
axlero-ott-api/
├── src/
│   ├── api/
│   │   └── routes/
│   ├── core/
│   │   ├── config.py
│   │   └── database.py
│   ├── models/
│   │   ├── base.py
│   │   ├── user.py
│   │   ├── title.py
│   │   ├── genre.py
│   │   └── platform.py
│   ├── schemas/
│   ├── services/
│   └── main.py
├── tests/
│   └── test_main.py
├── alembic/
│   └── versions/
├── alembic.ini
├── requirements.txt
├── .env.example
└── README.md