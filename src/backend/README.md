# Výberko Backend API

Digital selection procedures (VK - Výberové konania) management system.

## Features

- **User Management**: Multi-role authentication (Admin, Super Admin, Candidate, Commission, Vecný Gestor)
- **Organization Management**: Manage organizations and VK procedures
- **Test Management**: Create and manage test banks with questions and choices
- **Test Taking**: Timed test execution with automatic scoring
- **Oral Evaluation**: Commission scoring and real-time rankings
- **Audit Logging**: Comprehensive activity tracking
- **Session Management**: JWT-based authentication with session control

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with asyncpg
- **ORM**: SQLAlchemy 2.0 (async)
- **Validation**: Pydantic v2
- **Migrations**: Alembic
- **Authentication**: JWT with passlib (bcrypt)

## Setup

### Prerequisites

- Docker & Docker Compose
- Python 3.12+ (for local development)

### Quick Start with Docker

1. Copy environment file:
```bash
cp .env.example .env
# Edit .env with your settings
```

2. Start services:
```bash
docker-compose up -d
```

3. API will be available at: `http://localhost:8000`
4. Interactive API docs: `http://localhost:8000/docs`

### Local Development

1. Install dependencies:
```bash
pip install uv
uv sync
```

2. Run migrations:
```bash
alembic upgrade head
```

3. Initialize default data:
```bash
python -m app.db.init_db
```

4. Start server:
```bash
uvicorn app.main:app --reload
```

## API Endpoints

### Authentication (`/api/auth`)

- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user info
- `POST /api/auth/change-password` - Change password
- `GET /api/auth/sessions` - List active sessions
- `DELETE /api/auth/sessions/{session_id}` - Terminate session
- `POST /api/auth/logout` - Logout all sessions

### Organizations (`/api/organizations`)

- `POST /api/organizations` - Create organization (admin)
- `GET /api/organizations` - List organizations
- `GET /api/organizations/{id}` - Get organization
- `PATCH /api/organizations/{id}` - Update organization (admin)
- `DELETE /api/organizations/{id}` - Delete organization (admin)

### Users (`/api/users`)

- `POST /api/users` - Create user (admin)
- `POST /api/users/bulk` - Bulk create users (CSV import)
- `GET /api/users` - List users (filter by organization)
- `GET /api/users/{id}` - Get user details
- `PATCH /api/users/{id}` - Update user (admin)
- `DELETE /api/users/{id}` - Delete user (admin)

### VK - Selection Procedures (`/api/vks`)

- `POST /api/vks` - Create VK (admin)
- `GET /api/vks` - List VKs with statistics
- `GET /api/vks/{id}` - Get VK details
- `PATCH /api/vks/{id}` - Update VK (admin)
- `DELETE /api/vks/{id}` - Delete VK (admin)

### Candidates (`/api/candidates`)

- `POST /api/candidates` - Create candidate with person data
- `POST /api/candidates/bulk` - Bulk create candidates
- `GET /api/candidates` - List candidates (filter by VK)
- `GET /api/candidates/{id}` - Get candidate details
- `DELETE /api/candidates/{id}` - Delete candidate (admin)

### Tests (`/api/tests`)

#### Test Banks
- `POST /api/tests/banks` - Create test bank with questions
- `GET /api/tests/banks` - List test banks
- `GET /api/tests/banks/{id}` - Get test bank with questions
- `PATCH /api/tests/banks/{id}` - Update test bank
- `DELETE /api/tests/banks/{id}` - Delete test bank (admin)

#### Test Assignments
- `POST /api/tests/assignments` - Assign test to VK (admin)
- `GET /api/tests/assignments` - List assignments (filter by VK)
- `GET /api/tests/assignments/{id}` - Get assignment details
- `PATCH /api/tests/assignments/{id}` - Update assignment (admin)
- `DELETE /api/tests/assignments/{id}` - Delete assignment (admin)

### Test Attempts (`/api/attempts`)

- `POST /api/attempts/{candidate_id}/start` - Start test attempt
- `POST /api/attempts/{attempt_id}/submit` - Submit test with answers
- `GET /api/attempts/{attempt_id}` - Get attempt details with responses
- `GET /api/attempts/candidate/{candidate_id}` - List candidate's attempts

### Evaluations (`/api/evaluations`)

#### Evaluation Criteria
- `POST /api/evaluations/criteria` - Create evaluation criterion (admin)
- `GET /api/evaluations/criteria?vk_id={id}` - List criteria for VK
- `PATCH /api/evaluations/criteria/{id}` - Update criterion (admin)

#### Commission Scores
- `POST /api/evaluations/scores` - Create/update commission score
- `GET /api/evaluations/scores` - List scores (filter by VK/candidate)
- `PATCH /api/evaluations/scores/{id}` - Update score

#### Summary & Rankings
- `GET /api/evaluations/vk/{vk_id}/summary` - Get evaluation summary with rankings

### Audit Logs (`/api/audit`)

- `GET /api/audit` - List audit logs with filters (admin)
- `GET /api/audit/organization/{id}` - Get organization audit logs
- `GET /api/audit/user/{id}` - Get user audit logs
- `GET /api/audit/entity/{type}/{id}` - Get entity audit logs

## Database Models

### IAM (Identity & Access Management)
- `UserAccount` - User accounts with roles
- `Role` - User roles
- `UserRole` - User-role mapping
- `MfaMethod` - MFA settings
- `Session` - Active sessions
- `PasswordResetToken` - Password reset tokens
- `BreakGlassEvent` - Emergency access events

### Organization & VK
- `Organization` - Organizations
- `VK` - Selection procedures with header JSON
- `Person` - Person details
- `Candidate` - VK candidates
- `CommissionMember` - Commission members per VK
- `VecnyGestor` - Subject matter experts

### Tests
- `TestBank` - Test collections
- `TestQuestion` - Questions with metadata
- `TestChoice` - Answer choices (one correct per question)
- `VKTestAssignment` - Test assignments to VK with timers and passing scores

### Attempts & Responses
- `CandidateTestAttempt` - Test attempts with scores
- `CandidateTestResponse` - Individual answers with correctness

### Evaluation
- `VKEvaluationCriterion` - Evaluation criteria per VK
- `CommissionScore` - Scores from commission members

### Files & Documents
- `FileAsset` - Uploaded files
- `SharepointImport` - Import records
- `DocumentTemplate` - Document templates
- `GeneratedDocument` - Generated documents with versioning

### Audit
- `AuditLog` - Comprehensive activity logging

## Authentication

All endpoints (except `/health`, `/`, `/api/auth/login`) require JWT authentication.

### Getting a Token

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "password": "your-password"
  }'
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "user_id": "uuid",
  "roles": ["admin"]
}
```

### Using the Token

Include in Authorization header:
```bash
curl -X GET http://localhost:8000/api/users \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Role-Based Access Control

- **Super Admin**: Full system access
- **Admin**: Organization and VK management, user creation, test management
- **Vecný Gestor**: Test creation and management
- **Commission**: Candidate evaluation and scoring
- **Candidate**: Test taking

## Key Features Implementation

### Test Creation
Tests are created with a unified in-app interface (not via Word import). Each test bank contains:
- Multiple questions with single correct answer
- Point values per question
- Question metadata

### Test Taking
- Server-side timer enforcement
- Auto-submit on time expiry
- Immediate scoring against answer key
- Pass/fail based on passing score threshold

### Oral Evaluation
- Multiple criteria per VK
- Commission members assign scores per criterion per candidate
- Automatic average calculation
- Real-time ranking
- Success percentage calculation

### Document Generation
- Templates stored as file assets
- Generated documents with versioning
- VK header automatically inserted
- Audit trail for all generations

### Security
- JWT-based authentication
- Password hashing with bcrypt
- Role-based access control
- Session management with termination
- Comprehensive audit logging

## Development

### Running Tests
```bash
pytest
```

### Creating Migrations
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Code Quality
```bash
# Format
black app/

# Lint
ruff check app/

# Type check
mypy app/
```

## Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `POSTGRES_*`: Database connection
- `JWT_SECRET_KEY`: JWT signing key (change in production!)
- `JWT_ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time
- `BACKEND_CORS_ORIGINS`: Allowed CORS origins

## License

Copyright © 2025 Výberko Team
