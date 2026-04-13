# AI Workflow Automation Platform

A full-stack web application for creating automated workflows with AI agents. Think of it as a mini n8n with agentic AI capabilities.

## Features

- **User Authentication**: JWT-based login/signup system
- **Task Management**: Full CRUD with priorities and deadlines
- **Workflow Builder**: Visual drag-and-drop workflow designer
- **AI Agent System**: Natural language processing with tool calling
- **Chat Interface**: Interactive AI assistant for task management
- **Automation Engine**: Execute workflows automatically
- **API Integrations**: Mock email, weather, and calendar APIs

## Tech Stack

### Backend
- FastAPI (Python)
- PostgreSQL
- SQLAlchemy ORM
- JWT Authentication
- OpenAI API integration

### Frontend
- React 18 (Vite)
- Tailwind CSS
- React Flow (workflow builder)
- Lucide Icons
- Axios

### Infrastructure
- Docker + Docker Compose
- Nginx (reverse proxy)
- Redis (caching/background tasks)

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- OpenAI API key (for AI features)

### Run with Docker

1. Clone the repository
2. Set your OpenAI API key (optional):
```bash
export OPENAI_API_KEY=your_key_here
```

3. Start all services:
```bash
docker-compose up -d
```

4. Access the application:
- Frontend: http://localhost
- API Docs: http://localhost/api/docs
- Backend API: http://localhost/api/v1

5. Create the database tables (first time only):
```bash
docker-compose exec backend python -c "from app.db.database import create_tables; create_tables()"
```

6. Seed sample data:
```bash
docker-compose exec backend python scripts/seed_data.py
```

### Demo Credentials
- Email: `demo@example.com`
- Password: `demo123`

## Development Setup

### Backend Only

1. Navigate to backend:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set environment variables:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Run the server:
```bash
uvicorn app.main:app --reload
```

### Frontend Only

1. Navigate to frontend:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run development server:
```bash
npm run dev
```

## API Documentation

FastAPI automatically generates interactive API documentation:

- Swagger UI: http://localhost/api/docs
- ReDoc: http://localhost/api/redoc

## Project Structure

```
containerized/
├── backend/
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Config and security
│   │   ├── db/           # Database setup
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   └── services/     # Business logic
│   ├── scripts/          # Utility scripts
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/          # API client
│   │   ├── components/   # React components
│   │   ├── contexts/     # React contexts
│   │   ├── hooks/        # Custom hooks
│   │   ├── pages/        # Page components
│   │   └── services/     # Frontend services
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
└── README.md
```

## Architecture Overview

### Workflow Execution Flow

1. **Trigger**: Event, schedule, or manual execution initiates workflow
2. **AI Agent**: Processes natural language, makes decisions
3. **Actions**: Execute tasks like creating todos, sending notifications
4. **Conditions**: Branch workflow based on logic
5. **Completion**: Workflow finishes and logs results

### AI Agent Loop

1. **Input**: User provides natural language goal
2. **Planning**: AI breaks goal into steps
3. **Tool Selection**: AI chooses appropriate tools
4. **Execution**: System executes tools
5. **Response**: AI provides summary to user

## Available Tools

The AI agent can use these tools:
- `create_task` - Create a new task
- `get_tasks` - List user's tasks
- `create_workflow` - Create a workflow automation
- `get_weather` - Get weather for a location
- `plan_day` - Create a daily plan from tasks

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `REDIS_URL` | Redis connection string | Yes |
| `SECRET_KEY` | JWT signing key | Yes |
| `OPENAI_API_KEY` | OpenAI API key | No (AI features disabled without) |
| `FRONTEND_URL` | Frontend CORS origin | Yes |

## License

MIT License - feel free to use this project for learning or building your own automation platform.

## Contributing

This is a demo project for educational purposes. Feel free to fork and extend it with additional features like:
- Real-time WebSocket updates
- More workflow node types
- Third-party API integrations (Slack, Gmail, etc.)
- Workflow scheduling with Celery Beat
- Multi-user collaboration
