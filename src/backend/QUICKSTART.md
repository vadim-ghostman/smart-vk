# SmartVK Backend - Quick Start Guide

## 🚀 Get Started in 3 Minutes

### Prerequisites
- Docker & Docker Compose installed
- That's it! No Python installation needed.

### Step 1: Clone and Setup (30 seconds)

```bash
cd /home/dmytrosachenko/files/hackathon/smart-vk/src/backend

# Copy environment file
cp .env.example .env
```

### Step 2: Start Everything (2 minutes)

```bash
# Start database and API
docker-compose up -d

# Watch logs
docker-compose logs -f api
```

Wait for:
```
Running database migrations...
Initializing default roles...
Creating default admin user...
Starting application...
```

### Step 3: Test It! (30 seconds)

Open your browser: **http://localhost:8000/docs**

You'll see interactive API documentation with all 48 endpoints ready to use!

## 🔐 Default Credentials

```
Email: admin@smartvk.sk
Password: admin123
```

⚠️ **Change this password immediately in production!**

## 📝 First API Call

### Using the Swagger UI (http://localhost:8000/docs)

1. Click on **POST /api/auth/login**
2. Click **"Try it out"**
3. Enter credentials:
```json
{
  "email": "admin@smartvk.sk",
  "password": "admin123"
}
```
4. Click **Execute**
5. Copy the `access_token` from response
6. Click **Authorize** button (top right)
7. Paste: `Bearer YOUR_TOKEN`
8. Now you can test any endpoint!

### Using cURL

```bash
# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@smartvk.sk",
    "password": "admin123"
  }'

# Save the token, then use it:
TOKEN="your-token-here"

# List organizations
curl http://localhost:8000/api/organizations \
  -H "Authorization: Bearer $TOKEN"

# Create a VK
curl -X POST http://localhost:8000/api/vks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "organization_id": "YOUR-ORG-ID",
    "title": "Software Developer Position",
    "code": "VK-2025-001",
    "header_json": {
      "position": "Developer",
      "department": "IT"
    }
  }'
```

## 🧪 Test Complete Workflow

Run the included test script:

```bash
# Install requests (if testing outside Docker)
pip install requests

# Run test workflow
python test_api.py
```

This will:
- ✅ Login as admin
- ✅ Create a VK
- ✅ Create evaluation criteria
- ✅ Create a test bank with questions
- ✅ Assign test to VK
- ✅ Create a candidate

## 🛠️ Development Commands

```bash
# View logs
docker-compose logs -f api

# Restart API only
docker-compose restart api

# Access database
docker-compose exec db psql -U smartvk -d smartvk

# Run migrations manually
docker-compose exec api alembic upgrade head

# Create new migration
docker-compose exec api alembic revision --autogenerate -m "description"

# Stop everything
docker-compose down

# Clean restart (removes data!)
docker-compose down -v
docker-compose up -d
```

## 📚 Key Endpoints Overview

### Authentication
- `POST /api/auth/login` - Get JWT token
- `GET /api/auth/me` - Current user info

### Admin Setup
- `POST /api/organizations` - Create organization
- `POST /api/users` - Create user
- `POST /api/users/bulk` - Bulk import users

### VK Management
- `POST /api/vks` - Create selection procedure
- `GET /api/vks` - List VKs with stats

### Test Management
- `POST /api/tests/banks` - Create test with questions
- `POST /api/tests/assignments` - Assign test to VK

### Candidate Flow
- `POST /api/candidates` - Register candidate
- `POST /api/attempts/{candidate_id}/start` - Start test
- `POST /api/attempts/{attempt_id}/submit` - Submit answers

### Evaluation
- `POST /api/evaluations/criteria` - Define criteria
- `POST /api/evaluations/scores` - Commission scoring
- `GET /api/evaluations/vk/{vk_id}/summary` - Rankings

## 🎯 Demo Workflow for Hackathon

### Scenario: Software Developer Selection

1. **Login as Admin** → `/api/auth/login`
2. **Create VK** → `/api/vks`
   ```json
   {
     "title": "Senior Developer Position",
     "header_json": {
       "position": "Senior Software Developer",
       "department": "R&D",
       "salary_range": "3000-4500 EUR",
       "location": "Bratislava"
     }
   }
   ```

3. **Define Evaluation Criteria** → `/api/evaluations/criteria`
   - Technical Knowledge (30 pts)
   - Communication (20 pts)
   - Problem Solving (25 pts)
   - Team Fit (25 pts)

4. **Create Technical Test** → `/api/tests/banks`
   - 10 Python questions
   - 20 points each
   - Passing score: 140/200

5. **Assign Test to VK** → `/api/tests/assignments`
   - Timer: 60 minutes
   - Active from: today

6. **Register Candidates** → `/api/candidates/bulk`
   - Import 5 candidates
   - Each gets registration code

7. **Candidate Takes Test** → `/api/attempts/{id}/start` + `/submit`
   - Automatic scoring
   - Pass/fail status

8. **Commission Evaluates** → `/api/evaluations/scores`
   - Each member scores each candidate
   - Automatic averaging

9. **View Final Rankings** → `/api/evaluations/vk/{id}/summary`
   - Sorted by total score
   - Written + Oral scores
   - Success percentages
   - Clear winner!

## 🔍 Troubleshooting

### API won't start
```bash
# Check logs
docker-compose logs api

# Common issues:
# - Database not ready: wait 30s and check again
# - Port 8000 in use: change in docker-compose.yml
```

### Database connection errors
```bash
# Restart database
docker-compose restart db

# Check database is running
docker-compose ps
```

### Reset everything
```bash
docker-compose down -v
docker-compose up -d
```

## 📖 Full Documentation

- **API Docs**: http://localhost:8000/docs (interactive)
- **ReDoc**: http://localhost:8000/redoc (pretty)
- **README.md**: Full technical documentation
- **IMPLEMENTATION.md**: Complete feature overview

## ✅ You're Ready!

The system is now running with:
- ✅ 48 API endpoints
- ✅ Complete authentication
- ✅ Role-based access control
- ✅ Test management & taking
- ✅ Oral evaluation
- ✅ Automatic scoring & ranking
- ✅ Audit logging
- ✅ Multi-VK support

**Start building your demo!** 🎉
