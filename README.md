# Výberko

> [!IMPORTANT]
> **Výberko** is a comprehensive digital selection procedures (VK - Výberové konania) management system designed for modern recruitment and evaluation processes.

A full-stack application built with **FastAPI** backend and **Next.js** frontend, featuring role-based access control, automated testing, oral evaluation, and comprehensive audit logging.

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 23+ (for frontend development)

### Backend Setup
```bash
cd src/backend
cp .env.example .env
docker-compose up -d
```

### Frontend Setup
```bash
cd src/frontend
npm install
npm run dev
```

> [!TIP]
> The backend will automatically initialize with default data including an admin user.

## 🔐 Default Credentials

```
Email:    admin@vyberko.sk
Password: admin123
```

> [!WARNING]
> Change these credentials immediately in production environments!

## 🏗️ Architecture

### Backend (FastAPI)
- **Framework**: FastAPI with async/await
- **Database**: PostgreSQL with SQLAlchemy 2.0
- **Authentication**: JWT with role-based access control + MFA
- **API**: 48+ RESTful endpoints with OpenAPI documentation
- **Real-time**: WebSocket support for audio streaming
- **AI Integration**: OpenAI GPT-4 and Whisper for analysis
- **External APIs**: SharePoint integration for document management

### Frontend (Next.js)
- **Framework**: Next.js 15 with App Router
- **UI**: Modern React components with TypeScript
- **State Management**: TanStack Query for API state
- **Styling**: Tailwind CSS with custom components

## 👥 User Roles

| Role | Access Level | Capabilities |
|------|-------------|--------------|
| **Super Admin** | System-wide | Full system access, user management |
| **Admin** | Organization | VK management, user creation, test management |
| **Vecný Gestor** | Subject Expert | Test creation and management |
| **Commission** | Evaluation | Candidate scoring and evaluation |
| **Candidate** | Participant | Test taking, results viewing |

## 🎯 Key Features

### 📋 Selection Procedures (VK)
- Create and manage selection procedures
- Custom header fields with JSON metadata
- Multi-VK support with context switching
- Comprehensive statistics and reporting

### 🎤 Audio & AI Features
- **Real-time Audio Capture**: WebSocket-based streaming
- **AI Transcription**: Automatic speech-to-text conversion
- **AI Analysis**: GPT-4 powered candidate evaluation
- **Session Recording**: Complete interview session management

### 📝 Test Management
- **Test Banks**: Create question banks with multiple choice questions
- **Test Assignment**: Assign tests to VKs with timers and passing scores
- **Automatic Scoring**: Server-side timer enforcement and immediate scoring
- **Question Types**: Single correct answer with point values

### 👥 Candidate Management
- Bulk candidate registration
- Registration code generation
- Test attempt tracking
- Results and rankings

### 🎤 Oral Evaluation
- **Evaluation Criteria**: Define custom criteria per VK
- **Commission Scoring**: Multiple evaluators per candidate
- **AI-Powered Analysis**: Automated candidate assessment
- **Real-time Rankings**: Automatic average calculation
- **Success Percentages**: Clear pass/fail determination

### 🎤 Audio Sessions & AI Analysis
- **Real-time Audio Streaming**: WebSocket-based audio capture and processing
- **AI-Powered Transcription**: Whisper integration for automatic speech-to-text
- **AI Evaluation Suggestions**: GPT-4 analysis of candidate responses
- **Session Management**: Track and analyze interview sessions

### 📄 Document Management
- **SharePoint Integration**: Import documents from SharePoint folders
- **Document Templates**: Create and manage document templates
- **Generated Documents**: Version-controlled document generation
- **File Asset Management**: Secure file storage and retrieval

### 🔐 Advanced Security
- **Multi-Factor Authentication (MFA)**: TOTP support with Google Authenticator
- **Session Management**: Active session tracking and termination
- **Password Security**: bcrypt hashing with secure password policies
- **Break-glass Access**: Emergency access controls

### 📊 Audit & Monitoring
- Comprehensive audit logging
- User activity tracking
- System event monitoring
- Compliance reporting

## 🛠️ Development

### Backend
```bash
cd src/backend
# Install dependencies
uv sync
# Run database migrations
alembic upgrade head
# Start development server
uvicorn app.main:app --reload
```

### Frontend
```bash
cd src/frontend
npm install
npm run dev
```

### API Documentation
- **Swagger UI**: http://localhost:8000/docs (Interactive API documentation)
- **ReDoc**: http://localhost:8000/redoc (Alternative documentation format)
- **Health Check**: http://localhost:8000/health (System status)

## 📁 Project Structure

```
smart-vk/
├── src/
│   ├── backend/           # FastAPI backend
│   │   ├── app/
│   │   │   ├── api/       # API routes (9 modules)
│   │   │   ├── crud/      # Database operations
│   │   │   ├── models/    # SQLAlchemy models
│   │   │   ├── schemas/   # Pydantic schemas
│   │   │   └── utils/     # Utilities
│   │   ├── docker-compose.yml
│   │   └── README.md
│   └── frontend/          # Next.js frontend
│       ├── src/
│       │   ├── app/       # App Router pages
│       │   ├── components/ # React components
│       │   ├── hooks/     # Custom hooks
│       │   └── types/     # TypeScript types
│       └── README.md
└── README.md
```

## 🔧 Configuration

### Environment Variables
See `.env.example` files in both backend and frontend directories for configuration options.

### Key Settings
- **Database**: PostgreSQL connection settings
- **JWT**: Secret key and token expiration
- **CORS**: Allowed origins for API access

## 🚀 Deployment

### Docker Deployment
```bash
# Backend
cd src/backend
docker-compose up -d

# Frontend
cd src/frontend
npm run build
npm start
```

### Production Considerations
- Change default credentials
- Configure proper CORS origins
- Set up SSL/TLS certificates
- Configure database backups
- Set up monitoring and logging

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Multi-Factor Authentication**: TOTP support with Google Authenticator
- **Role-Based Access Control**: Granular permissions
- **Password Hashing**: bcrypt encryption
- **Session Management**: Active session tracking and termination
- **Audit Logging**: Comprehensive activity tracking
- **Input Validation**: Pydantic schema validation
- **Break-glass Access**: Emergency access controls

> [!NOTE]
> This system is designed for production use with proper security configurations. Always change default credentials and configure appropriate security settings before deployment.