# System Architecture

## Overview

This project is an intelligent movie recommendation and engagement platform. It learns each user's favorite films, genres, moods, and viewing habits through natural conversation, stores that knowledge in structured and semantic form, and uses it to deliver personalized recommendations and timely notifications.

The repository currently contains the **FastAPI backend foundation** — a modular monolith with user management and health checks. Chat, recommendations, vector search, notifications, and OpenAI integration are planned but not yet implemented.

| Capability | Status | Description |
|---|---|---|
| **User management** | Implemented | Create and list users; PostgreSQL persistence |
| **Health checks** | Implemented | Service liveness endpoint |
| **Preference learning** | Planned | Extract and update tastes from chat, ratings, and watch history |
| **Conversational interface** | Planned | Context-aware dialogues about movies and moods |
| **Personalized recommendations** | Planned | Rank films by user profile and intent |
| **Interest-based notifications** | Planned | Alerts for new releases and streaming availability |

For folder layout, naming conventions, and how to add modules, see [STRUCTURE.md](STRUCTURE.md).

---

## Current Architecture (Implemented)

The backend follows a **modular monolith** pattern: shared infrastructure in `service/core/`, feature code in `service/modules/`.

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT (future)                         │
│              Mobile App  ·  Web App  ·  Push Client             │
└───────────────────────────────┬─────────────────────────────────┘
                                │ REST
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                           │
│                                                                 │
│  main.py  →  /api/v1  →  modules/router.py (api_router)        │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐                             │
│  │ health module│  │ user module  │                             │
│  │ GET /health  │  │ GET/POST     │                             │
│  │              │  │ /users       │                             │
│  └──────────────┘  └──────┬───────┘                             │
│                           │                                     │
│  core/  config · database · deps · base_model                 │
└───────────────────────────┼─────────────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
     ┌─────────────────┐         ┌─────────────────┐
     │   PostgreSQL    │         │     Redis       │
     │   (users table) │         │  (configured,   │
     │                 │         │   not used yet) │
     └─────────────────┘         └─────────────────┘
```

### Request flow

```
HTTP Request
    ↓
service/main.py          (FastAPI app, prefix /api/v1)
    ↓
modules/router.py        (api_router)
    ↓
modules/<name>/router.py (endpoint handler)
    ↓
modules/<name>/schemas.py (Pydantic validation & serialization)
    ↓
modules/<name>/model.py  (SQLAlchemy ORM, if applicable)
    ↓
HTTP Response
```

### Implemented modules

| Module | Path | Description |
|---|---|---|
| **health** | `GET /api/v1/health` | Returns service status and `APP_NAME` |
| **user** | `GET /api/v1/users`, `POST /api/v1/users` | List and create users |

### Database entities (current)

| Entity | Table | Fields |
|---|---|---|
| `User` | `users` | `id`, `email` (unique), `full_name` (optional) |

Migrations are managed with Alembic under `service/alembic/`. The `User` model is registered in `alembic/env.py` for autogenerate.

### Technology stack (current)

| Layer | Choice |
|---|---|
| Language / runtime | Python 3 |
| Web framework | FastAPI 0.115 |
| ORM | SQLAlchemy 2.0 |
| Migrations | Alembic |
| Database | PostgreSQL 15 |
| Cache / queue (reserved) | Redis (URL configured, no usage yet) |
| Auth (reserved) | JWT secret + passlib in dependencies; not wired to routes |
| API docs | Swagger UI at `/doc` via `fastapi-swagger` |
| Local dev | Docker Compose (`backend`, `db`, `redis`, `smtp4dev`) |

### Configuration

Environment variables are loaded from `.env` in the project root (see `.env.example`):

| Variable | Purpose |
|---|---|
| `APP_NAME` | Application title (default: `Todo API`) |
| `DEBUG` | Debug mode flag |
| `SQLALCHEMY_DATABASE_URL` | PostgreSQL connection string |
| `JWT_SECRET_KEY` | Secret for future JWT auth |
| `REDIS_URL` | Redis connection string |

### API surface (current)

| Method | Path | Description |
|---|---|---|
| GET | `/` | Root welcome message |
| GET | `/doc` | Swagger UI |
| GET | `/api/v1/health` | Health check |
| GET | `/api/v1/users` | List all users |
| POST | `/api/v1/users` | Create a user |

---

## Target Architecture (Planned)

The full product adds an AI layer, vector search, and notification delivery on top of the existing modular backend.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                   │
│         Mobile App  ·  Web App  ·  Push Notification Client                 │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │ REST / WebSocket
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         FastAPI Backend                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ user module  │  │ chat module  │  │ reco module  │  │ notification mod │  │
│  │  (exists)    │  │  (planned)   │  │  (planned)   │  │    (planned)     │  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └────────┬─────────┘  │
│         │                 │                 │                    │           │
│         └─────────────────┴────────┬────────┴────────────────────┘           │
│                                      │                                       │
│                          Orchestration & Business Logic                      │
└──────────────────────────────────┬──────────────────────────────────────────┘
                                   │
          ┌────────────────────────┼────────────────────────┐
          │                        │                        │
          ▼                        ▼                        ▼
┌──────────────────┐   ┌──────────────────────┐   ┌──────────────────────┐
│    PostgreSQL    │   │   Vector Database    │   │    OpenAI APIs       │
│  (relational)    │   │   (embeddings)       │   │                      │
│                  │   │                      │   │  · Chat Completions  │
│  · users         │   │  · Movie embeddings  │   │  · Embeddings        │
│  · preferences   │   │  · User taste vectors│   │  · Moderation        │
│  · movies        │   │  · Conversation ctx  │   │                      │
│  · watch history │   │  · Semantic index    │   └──────────┬───────────┘
│  · notifications │   └──────────┬───────────┘              │
└──────────────────┘              │                          │
                                  │                          │
                                  ▼                          │
                       ┌──────────────────────┐              │
                       │      AI Agent        │◄─────────────┘
                       │  (Orchestration)     │
                       │                      │
                       │  · Intent detection  │
                       │  · RAG retrieval     │
                       │  · Response gen      │
                       │  · Preference extract│
                       └──────────────────────┘
```

Each planned capability maps to a future module under `service/modules/` (same pattern as `user` and `health`).

### Planned modules

| Module | Role |
|---|---|
| **chat** | Conversation sessions, message history, streaming responses |
| **recommendation** | Vector similarity + business rules to rank films |
| **notification** | Match events to user profiles; push/email/in-app delivery |
| **catalog** | Ingest and normalize movie metadata (TMDB, OMDb, etc.) |

### Planned relational entities

| Entity | Purpose |
|---|---|
| `user_preferences` | Genres, favorite directors/actors, dislikes, mood tags |
| `movies` | Title, year, genres, cast, synopsis, poster URLs, streaming links |
| `watch_history` | Watched titles, timestamps, optional ratings |
| `conversations` | Session metadata |
| `messages` | Chat turn history |
| `notifications` | Sent alerts, delivery status, engagement tracking |
| `recommendation_logs` | Shown, accepted, or dismissed suggestions |

### Vector database (planned)

High-dimensional embeddings for semantic search beyond keyword matching.

| Content | Purpose |
|---|---|
| Movie synopses + metadata | Mood/theme similarity |
| User taste summaries | Evolving profile as a searchable vector |
| Conversation snippets | Long-term memory for RAG |
| Curated collections | Semantic queries like "films like X but lighter" |

**Candidate technologies:** pgvector, Pinecone, Qdrant, Weaviate, or Milvus.

### AI agent workflows (planned)

#### Conversational chat

```
User message
    → Backend receives & authenticates
    → AI Agent: detect intent (recommendation, question, preference update)
    → RAG: retrieve user taste vector + relevant context from Vector DB
    → OpenAI Chat Completions: generate response with retrieved context
    → Backend: persist message, extract preferences, update embeddings async
    → Stream response to client
```

#### Preference extraction

After meaningful exchanges, identify liked/disliked genres, mood signals, hard constraints, and implicit signals from past recommendations. Write to PostgreSQL and refresh the user's taste embedding.

#### Recommendation generation

```
Trigger (chat request, homepage load, scheduled job)
    → Load user profile + taste vector
    → Semantic search: top-K candidate movies
    → Re-rank (already watched, age rating, availability)
    → Optional: natural-language explanation per pick
    → Return ranked list with reasons
```

#### Notification content

When a matching event occurs, select affected users and optionally craft personalized copy via the AI agent.

### OpenAI integration (planned)

All calls go through the backend — never from the client.

| API | Usage |
|---|---|
| **Chat Completions** (`gpt-4o`, `gpt-4o-mini`) | Conversational replies, recommendation explanations |
| **Embeddings** (`text-embedding-3-small` / `large`) | Movie and user-profile vectors |
| **Moderation** | Screen user input and model output |

---

## Data Flow Diagrams (Planned)

### User onboarding & preference building

```mermaid
sequenceDiagram
    participant U as User (Client)
    participant B as Backend
    participant DB as PostgreSQL
    participant VDB as Vector DB
    participant OAI as OpenAI
    participant A as AI Agent

    U->>B: Sign up / complete taste quiz
    B->>DB: Create user & initial preferences
    B->>OAI: Generate taste embedding
    OAI-->>B: Embedding vector
    B->>VDB: Upsert user taste vector
    U->>B: Start chat ("I love sci-fi noir")
    B->>A: Forward message + user context
    A->>VDB: Retrieve relevant context
    A->>OAI: Chat completion with RAG context
    OAI-->>A: Response + implicit preferences
    A-->>B: Reply + extracted preferences
    B->>DB: Update preferences
    B->>VDB: Refresh taste embedding
    B-->>U: Stream response
```

### Recommendation request

```mermaid
sequenceDiagram
    participant U as User
    participant B as Backend
    participant VDB as Vector DB
    participant DB as PostgreSQL
    participant A as AI Agent
    participant OAI as OpenAI

    U->>B: "Suggest something like Blade Runner"
    B->>A: Process recommendation intent
    A->>OAI: Embed query
    A->>VDB: Similarity search (movies)
    VDB-->>A: Top-K candidates
    A->>DB: Filter (watched, rating, availability)
    A->>OAI: Generate explanations for top picks
    A-->>B: Ranked recommendations
    B->>DB: Log recommendation event
    B-->>U: Display results
```

### Interest-based notification

```mermaid
sequenceDiagram
    participant Job as Scheduled Job
    participant B as Backend
    participant DB as PostgreSQL
    participant VDB as Vector DB
    participant A as AI Agent
    participant Push as Push Service
    participant U as User

    Job->>B: New movie / catalog update event
    B->>VDB: Find users with similar taste vectors
    B->>DB: Check notification prefs & dedup
    B->>A: Generate personalized message
    A-->>B: Notification copy
    B->>DB: Log notification
    B->>Push: Send push notification
    Push-->>U: "New film you'll love: ..."
```

---

## User Preference Model (Planned)

| Level | Source | Examples | Storage |
|---|---|---|---|
| **Explicit** | User-stated or quiz | "I like horror", "No subtitles" | PostgreSQL |
| **Implicit** | Behavior & chat | Clicked recommendations, sentiment in chat | PostgreSQL + derived tags |
| **Semantic** | Aggregated profile | Holistic taste vector | Vector DB |

Preference updates follow an **event-driven** pattern: significant interactions emit events that refresh the user's taste embedding.

---

## Notification Strategy (Planned)

**Trigger types:**

- New release matching top genres or favorite creators
- Watchlist item available on a subscribed platform
- Weekly personalized digest
- Follow-up after a recommendation was ignored or loved

**Matching logic:**

1. Similarity between event embedding and user taste vectors
2. Threshold and cooldown rules per user
3. Respect quiet hours, locale, and channel preferences
4. Personalized copy via the AI agent
5. Log delivery and track engagement

Local email testing uses **smtp4dev** (port 5000) in Docker Compose.

---

## Security & Privacy

| Concern | Current / Planned approach |
|---|---|
| API key protection | OpenAI keys server-side only (planned) |
| Authentication | `JWT_SECRET_KEY` configured; JWT routes not yet implemented |
| Data minimization | Retention policies for chat excerpts (planned) |
| Moderation | OpenAI Moderation API + blocklists (planned) |
| Consent | Explicit opt-in for notifications (planned) |
| Rate limiting | Per-user and global limits on chat/embedding calls (planned) |

---

## Scalability Considerations (Planned)

| Area | Strategy |
|---|---|
| Chat traffic | Horizontal scaling of stateless backend; WebSocket sticky sessions |
| Embedding pipeline | Async job queue via Redis (already in stack) |
| Vector search | Sharded vector DB; cache hot user profiles |
| OpenAI cost control | Smaller models for extraction; cache embeddings; batch requests |
| Notifications | Batch processing with deduplication; priority queues |

---

## Deployment

Single multi-stage `Dockerfile` with targets `development` and `production`.

| Environment | Compose overlay | Image target | Notes |
|---|---|---|---|
| Development | `docker-compose.dev.yml` | `development` | reload + bind-mount + smtp4dev |
| Staging | `docker-compose.stage.yml` | `production` | prod-like, smtp4dev, separate ports |
| Production | `docker-compose.prod.yml` | `production` | no bind-mount, no smtp4dev, DB/Redis internal |

Base stack: `backend`, `db` (PostgreSQL 16), `redis`. Dev/stage also start `smtp4dev`.

---

## Glossary

| Term | Definition |
|---|---|
| **Modular monolith** | Single deployable app with feature boundaries as modules (`service/modules/`) |
| **RAG** | Retrieval-Augmented Generation — enriching LLM prompts with retrieved context |
| **Embedding** | Numeric vector representing semantic meaning of text |
| **Taste vector** | Embedding summarizing a user's movie preferences |
| **Hybrid search** | Vector similarity combined with relational filters |

---

## Summary

**Today:** the project is a FastAPI modular monolith with PostgreSQL, Redis configured for future use, and auth/user foundations. See [STRUCTURE.md](STRUCTURE.md) for code layout and conventions.

**Target:** the same backend grows new modules for chat, recommendations, and notifications, backed by a vector database and OpenAI APIs, so users interact through natural conversation and receive personalized film suggestions and alerts.
