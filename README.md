# OTT Content Aggregator API

A backend REST API built with FastAPI and PostgreSQL for discovering movies and TV shows across different streaming platforms.

The project includes user authentication, catalog management, advanced filtering, and Redis caching to improve API performance.

## Features

- User registration and login using JWT authentication.
- Secure password hashing using Argon2.
- Create, retrieve, update, and delete catalog titles.
- Advanced filtering by genre, release year, and streaming platform.
- Combine multiple filters in a single request.
- Redis caching for frequently requested catalog queries.
- Automatic cache invalidation after catalog modifications.
- Asynchronous database operations.
- API documentation using Swagger UI.
- Automated testing using Pytest.

## Tech Stack

- **Language:** Python
- **Backend Framework:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy 2.0
- **Data Validation:** Pydantic
- **Database Migrations:** Alembic
- **Authentication:** JWT
- **Password Hashing:** Argon2
- **Caching:** Redis
- **Testing:** Pytest, Fakeredis

## Project Structure

```text
axlero-ott-api/
├── src/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   └── catalog.py
│   │   └── dependencies.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── redis.py
│   ├── models/
│   ├── schemas/
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── catalog_service.py
│   │   └── catalog_cache_service.py
│   └── main.py
├── tests/
├── alembic/
│   └── versions/
├── alembic.ini
├── requirements.txt
├── .env.example
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Raju-7163/axlero-ott-content-aggregator.git
```

Navigate to the project directory:

```bash
cd axlero-ott-api
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

Configure the required variables using your own local database credentials and secret key.

```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/ott_content_db

TEST_DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/ott_content_test_db

REDIS_URL=redis://127.0.0.1:6379/0

SECRET_KEY=your_secret_key

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Do not commit your actual `.env` file or expose your secret key.

### 5. Start PostgreSQL and Redis

Make sure PostgreSQL and your Redis-compatible server are running.

The default Redis configuration uses:

```text
Host: 127.0.0.1
Port: 6379
Database: 0
```

### 6. Run Database Migrations

```bash
alembic upgrade head
```

### 7. Start the FastAPI Application

```bash
uvicorn src.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## Authentication API

The project uses JWT-based authentication.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Login and receive an access token |
| GET | `/auth/me` | Get the authenticated user's details |

Protected endpoints require a valid JWT access token.

## Catalog API

| Method | Endpoint | Description |
|---|---|---|
| POST | `/catalog` | Create a catalog title |
| GET | `/catalog` | Retrieve catalog titles |
| GET | `/catalog/{id}` | Retrieve a title by ID |
| PUT | `/catalog/{id}` | Update a title |
| DELETE | `/catalog/{id}` | Delete a title |

## Advanced Catalog Filtering

The catalog API supports filtering using three query parameters:

- `genre`: Filter titles by genre.
- `release_year`: Filter titles by release year.
- `platform`: Filter titles by streaming platform.

### Example Requests

Filter by genre:

```text
GET /catalog?genre=Action
```

Filter by release year:

```text
GET /catalog?release_year=2024
```

Filter by streaming platform:

```text
GET /catalog?platform=Netflix
```

Combine all three filters:

```text
GET /catalog?genre=Action&release_year=2024&platform=Netflix
```

When multiple filters are provided, the API applies all of them together and returns titles matching the specified conditions.

Genre and platform filtering are case-insensitive.

## Redis Caching

Redis is integrated to reduce repeated database queries and improve catalog API response time.

### How Caching Works

1. A user sends a catalog request.
2. The API generates a cache key based on the supplied filters.
3. Redis is checked for an existing cached response.
4. If the response exists, Redis returns the cached data.
5. If the response does not exist, PostgreSQL is queried.
6. The database response is stored in Redis for future requests.

### Cache Configuration

| Setting | Value |
|---|---|
| Cache expiration | 300 seconds |
| Cache duration | 5 minutes |
| Cache key prefix | `catalog:v1:` |
| Redis database | 0 |

Different filter combinations use different cache keys.

### Cache Invalidation

To prevent outdated catalog responses, the application invalidates catalog cache entries after successful:

- Title creation.
- Title updates.
- Title deletion.

Redis failures are handled gracefully so that catalog requests can fall back to database results when caching is unavailable.

## Performance Benchmarking

Redis caching was tested by comparing average API response times for cache misses and cache hits.

### Benchmark Results

| Metric | Cache Miss | Cache Hit |
|---|---:|---:|
| Average response time | 26.74 ms | 6.04 ms |
| Data source | PostgreSQL | Redis |

### Performance Improvement

The measured response time improved by approximately **77.4%** when Redis served the cached response.

This demonstrates how caching can reduce repeated database queries and improve API response performance.

*Note: These are measurements from the local development environment. Actual response times may vary depending on system resources, network conditions, and database size.*

## Running Tests

Run the automated test suite using:

```bash
python -m pytest -v
```

The tests cover:

- API endpoints.
- Authentication.
- Catalog CRUD operations.
- Advanced filtering.
- Redis cache population.
- Cache hits.
- Different filter cache keys.
- Cache invalidation after catalog modifications.

The Redis cache tests use Fakeredis to simulate Redis operations during testing.

## API Documentation

FastAPI automatically generates interactive API documentation.

After starting the application, visit:

```text
http://127.0.0.1:8000/docs
```

You can explore endpoints, provide request data, authorize using JWT, and execute API requests directly through Swagger UI.

## Project Goal

The goal of this project is to develop a structured and scalable backend API while learning practical backend engineering concepts, including:

- REST API development.
- Database design and migrations.
- Authentication and authorization.
- Asynchronous programming.
- Advanced database filtering.
- Redis caching and performance optimization.
- Automated testing.
- Git and GitHub collaboration.