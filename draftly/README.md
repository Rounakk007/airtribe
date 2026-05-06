# Draftly — AI-Powered Gmail Reply Agent

Draftly is a Django REST API backend that connects to your Gmail account, fetches incoming emails, and uses Claude AI to generate context-aware reply drafts that match your personal writing style. You review, optionally edit, approve, and send replies — all through a clean REST API. The system stores a full audit log of every draft's lifecycle from generation to delivery.

---

## Tech Stack

| Component | Technology |
|---|---|
| Web framework | Django 4.2+ with Django REST Framework |
| Database | PostgreSQL 15 |
| Authentication | JWT via `djangorestframework-simplejwt` |
| Gmail integration | Google OAuth2 (`google-auth-oauthlib`, `google-api-python-client`) |
| Token encryption | Fernet symmetric encryption (`cryptography`) |
| AI draft generation | Anthropic Claude API (`anthropic` Python SDK) |
| Rate limiting | `django-ratelimit` |
| CORS | `django-cors-headers` |
| Config management | `python-dotenv` + `dj-database-url` |

---

## Setup Instructions

### Prerequisites

- Python 3.11+
- PostgreSQL 15 (or Docker)
- A Google Cloud project with the Gmail API enabled
- An Anthropic API key

### 1. Clone the repository

```bash
git clone <repo-url>
cd draftly
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start PostgreSQL (Docker)

```bash
docker run -d --name draftly-db \
  -e POSTGRES_USER=draftly \
  -e POSTGRES_PASSWORD=draftly \
  -e POSTGRES_DB=draftly \
  -p 5432:5432 postgres:15
```

### 5. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in all values (see the Environment Variables table below).

To generate a Fernet encryption key:
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 6. Run migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver 8091
```

### 8. Set up Google OAuth (one-time)

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a project → enable the **Gmail API**
3. Configure the **OAuth consent screen** (External) → add your test Gmail as a test user
4. Create **OAuth 2.0 credentials** (Web application type)
5. Add `http://localhost:8091/api/auth/gmail/callback/` as an authorised redirect URI
6. Copy the Client ID and Client Secret into your `.env`

---

## Environment Variables

| Variable | Description | Example |
|---|---|---|
| `SECRET_KEY` | Django secret key | `django-insecure-...` |
| `DEBUG` | Enable debug mode | `True` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://draftly:draftly@localhost:5432/draftly` |
| `ENCRYPTION_KEY` | Fernet key for token encryption | `abc123...==` |
| `GOOGLE_CLIENT_ID` | Google OAuth2 client ID | `1234...apps.googleusercontent.com` |
| `GOOGLE_CLIENT_SECRET` | Google OAuth2 client secret | `GOCSPX-...` |
| `GOOGLE_REDIRECT_URI` | OAuth2 callback URL | `http://localhost:8091/api/auth/gmail/callback/` |
| `ANTHROPIC_API_KEY` | Anthropic Claude API key | `sk-ant-...` |
| `EMAILS_TO_FETCH` | Max inbox emails to fetch per sync | `10` |
| `SENT_EMAILS_TO_ANALYSE` | Max sent emails for style analysis | `5` |
| `OAUTHLIB_INSECURE_TRANSPORT` | Allow HTTP in dev (dev only) | `1` |
| `CORS_ALLOWED_ORIGINS` | Comma-separated allowed origins | `http://localhost:3000,http://localhost:8000` |
| `MAX_SEND_RETRIES` | Max Gmail send retry attempts | `3` |
| `LOG_LEVEL` | Logging level for app loggers | `INFO` |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts | `localhost,127.0.0.1` |

---

## API Documentation

All endpoints except `/api/auth/register/`, `/api/auth/login/`, and `/api/auth/gmail/callback/` require a `Bearer` token in the `Authorization` header.

### Auth

#### POST /api/auth/register/
Create a new Draftly account.

**Request**
```json
{ "email": "user@example.com", "name": "Alice", "password": "Str0ngPass!" }
```
**Response** `201`
```json
{ "id": 1, "email": "user@example.com", "name": "Alice", "created_at": "..." }
```

---

#### POST /api/auth/login/
Obtain JWT tokens. Rate limited: **5 requests/minute per IP**.

**Request**
```json
{ "email": "user@example.com", "password": "Str0ngPass!" }
```
**Response** `200`
```json
{ "access": "<jwt>", "refresh": "<jwt>" }
```

---

#### POST /api/auth/logout/
Blacklist the refresh token.

**Request**
```json
{ "refresh": "<refresh-token>" }
```
**Response** `205` (empty body)

---

#### POST /api/auth/token/refresh/
Exchange a refresh token for a new access token.

**Request**
```json
{ "refresh": "<refresh-token>" }
```
**Response** `200`
```json
{ "access": "<new-jwt>" }
```

---

#### GET /api/auth/gmail/connect/
Get the Google OAuth2 authorization URL.

**Response** `200`
```json
{ "authorization_url": "https://accounts.google.com/o/oauth2/auth?..." }
```

---

#### GET /api/auth/gmail/callback/?code=...&state=...
OAuth2 redirect handler (called by Google). Exchanges code for tokens.

**Response** `200`
```json
{ "detail": "Gmail connected successfully.", "scopes": ["..."] }
```

---

#### DELETE /api/auth/gmail/disconnect/
Revoke Gmail access and delete stored tokens.

**Response** `204` (empty body)

---

#### GET /api/auth/gmail/status/
Check Gmail connection status and token health.

**Response** `200`
```json
{
  "connected": true,
  "status": "valid",
  "scopes": ["https://www.googleapis.com/auth/gmail.readonly", "..."],
  "expires_at": "2026-05-07T10:00:00Z"
}
```

---

### Emails

#### POST /api/emails/fetch/
Sync recent inbox emails from Gmail into the database. Rate limited: **10 requests/hour per user**.

```bash
curl -X POST http://localhost:8091/api/emails/fetch/ \
  -H "Authorization: Bearer $ACCESS"
```
**Response** `200`
```json
{ "fetched": 10, "new": 3, "emails": [{ "id": "...", "subject": "...", ... }] }
```

---

#### GET /api/emails/
List all stored emails for the current user.

**Response** `200` — array of email objects

---

#### GET /api/emails/<uuid>/
Retrieve a single stored email.

**Response** `200` — single email object

---

### Drafts

#### POST /api/drafts/generate/
Generate an AI reply draft. Rate limited: **20 requests/hour per user**.

```bash
curl -X POST http://localhost:8091/api/drafts/generate/ \
  -H "Authorization: Bearer $ACCESS" \
  -H "Content-Type: application/json" \
  -d '{"email_id": "<uuid>", "tone": "professional"}'
```
**Request** `{ "email_id": "<uuid>", "tone": "professional|casual|friendly|concise" }`
**Response** `201` — full draft detail object

---

#### GET /api/drafts/
List all drafts for the current user.

**Response** `200` — array of draft objects

---

#### GET /api/drafts/history/
Full audit log with sent details and failure info.

**Response** `200` — array of history objects including `sent_details` and `latest_failure`

---

#### GET /api/drafts/<uuid>/
Retrieve a single draft with full detail.

**Response** `200` — draft detail object

---

#### POST /api/drafts/<uuid>/approve/
Approve a generated draft.

```bash
curl -X POST http://localhost:8091/api/drafts/$DRAFT_ID/approve/ \
  -H "Authorization: Bearer $ACCESS"
```
**Response** `200` — updated draft (status: approved)

---

#### POST /api/drafts/<uuid>/edit/
Edit the draft body and auto-approve in one step.

**Request** `{ "new_body": "Hi Alex, thanks for reaching out..." }`
**Response** `200` — updated draft (status: approved, edited_body set)

---

#### POST /api/drafts/<uuid>/reject/
Reject a draft.

**Response** `200` — updated draft (status: rejected)

---

#### POST /api/drafts/<uuid>/send/
Send an approved draft via Gmail. Idempotent — safe to call twice.

```bash
curl -X POST http://localhost:8091/api/drafts/$DRAFT_ID/send/ \
  -H "Authorization: Bearer $ACCESS"
```
**Response** `200`
```json
{
  "draft_id": "<uuid>",
  "gmail_message_id": "18f2...",
  "thread_id": "18f2...",
  "sent_at": "2026-05-06T12:00:00Z",
  "idempotency_key": "<uuid>"
}
```

---

## Design Decisions

**Why Django REST Framework over FastAPI?**
DRF has a mature ecosystem (SimpleJWT, django-ratelimit), built-in admin, a battle-tested ORM integration, and explicit serializer validation. FastAPI is faster for pure async microservices, but Draftly's bottleneck is external API calls (Gmail, Claude), not request throughput.

**Why Fernet for token encryption?**
Fernet provides authenticated symmetric encryption with a built-in timestamp. It protects OAuth tokens at rest without the complexity of asymmetric key management. The key lives in the environment, never in the database or codebase.

**Why idempotency keys for sends?**
Network retries and UI double-taps can cause duplicate sends. A unique idempotency key per send attempt, checked before each Gmail API call, ensures a draft is sent exactly once regardless of how many times the send endpoint is called.

**Why database-backed retries over Celery?**
Adding Celery requires a message broker (Redis or RabbitMQ), a worker process, and deployment complexity. Database-backed retries with a management command cron job achieve the same reliability guarantee with zero additional infrastructure, which is appropriate for this project's scale.

**How style analysis works**
When generating a draft, Draftly fetches the user's N most recent sent emails and sends them to Claude with a prompt asking it to describe the user's writing style (tone, greeting, sign-off, sentence length, vocabulary). That style summary is injected as a cached system prompt block in the reply-generation call, so every draft sounds like the user wrote it.

---

## Cron Jobs

| Command | Schedule | Purpose |
|---|---|---|
| `python manage.py retry_failed_sends` | `*/5 * * * *` | Retry failed Gmail sends with exponential backoff (max 3 attempts) |
| `python manage.py check_token_health` | `0 */6 * * *` | Proactively refresh Gmail tokens expiring within 24 hours |

---

## Known Limitations & Future Improvements

- **No frontend** — currently API-only; a React/Next.js UI would complete the product
- **Single Gmail account per user** — the model supports one connected Gmail per Draftly account
- **No HTML email support** — drafts are sent as plain text; rich HTML replies are a natural next step
- **No push notifications** — token expiry and send failures are only surfaced via the status API and logs; webhook or email alerts would improve reliability
- **Style analysis on every generate** — the sent-email fetch and Claude style call run on each draft generation; caching the style summary per user (invalidated on new sent mail) would cut latency and cost
- **No attachment support** — the Gmail fetch strips attachments; supporting them would require storing binary data
