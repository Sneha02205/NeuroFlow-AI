# AI Workflow Automation Platform - Backend

FastAPI backend for the AI Workflow Automation Platform.

## Features

- JWT Authentication
- Task Management
- Workflow Builder
- AI Agent System with OpenAI
- Chat Interface
- Automation Engine

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your values
```

3. Run database migrations:
```bash
alembic upgrade head
```

4. Start the server:
```bash
uvicorn app.main:app --reload
```

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
