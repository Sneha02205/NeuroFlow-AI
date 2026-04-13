# Setup Guide for AI Workflow Platform

## Option 1: Docker Setup (Recommended for Production-like environment)

### Prerequisites
- Docker Desktop installed and running
- Docker Compose (included with Docker Desktop)

### Windows Installation Steps

1. **Install Docker Desktop**
   - Download from: https://www.docker.com/products/docker-desktop
   - Run installer and restart your computer
   - Open Docker Desktop and ensure it's running

2. **Start the Application**
   ```powershell
   cd c:\Users\prabh\OneDrive\Desktop\containerized
   docker compose up -d
   ```

3. **Seed Sample Data**
   ```powershell
   docker compose exec backend python scripts/seed_data.py
   ```

4. **Access the App**
   - Frontend: http://localhost
   - API Docs: http://localhost/api/docs

5. **Stop the Application**
   ```powershell
   docker compose down
   ```

---

## Option 3: Local Development Setup (PostgreSQL + Python + Node.js)

### Prerequisites
- Python 3.11+ installed
- PostgreSQL 15+ installed
- Node.js 20+ installed

### Windows Installation Steps

1. **Install PostgreSQL**
   - Download from: https://www.postgresql.org/download/windows/
   - Run installer, remember the password you set for postgres user
   - Add PostgreSQL bin folder to PATH (usually `C:\Program Files\PostgreSQL\15\bin`)

2. **Create Database**
   ```powershell
   # Open psql as postgres user
   psql -U postgres
   
   # In psql, create database
   CREATE DATABASE ai_workflow;
   \q
   ```

3. **Setup Backend**
   ```powershell
   cd c:\Users\prabh\OneDrive\Desktop\containerized\backend
   
   # Create virtual environment
   python -m venv venv
   
   # Activate it
   .\venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements-local.txt
   
   # Set environment variables (or create .env file)
   $env:DATABASE_URL = "postgresql://postgres:YOUR_PASSWORD@localhost:5432/ai_workflow"
   $env:SECRET_KEY = "your-secret-key-change-in-production"
   
   # Run the server
   uvicorn app.main:app --reload --port 8000
   ```

4. **Setup Frontend**
   ```powershell
   cd c:\Users\prabh\OneDrive\Desktop\containerized\frontend
   
   # Install dependencies
   npm install
   
   # Run dev server
   npm run dev
   ```

5. **Seed Data**
   ```powershell
   cd c:\Users\prabh\OneDrive\Desktop\containerized\backend
   .\venv\Scripts\activate
   python scripts\seed_data.py
   ```

6. **Access the App**
   - Frontend: http://localhost:5173
   - API Docs: http://localhost:8000/docs

---

## Troubleshooting

### Docker Issues
- **"docker compose not found"**: Use `docker-compose` (with hyphen) for older versions
- **Port already in use**: Stop other services using ports 80, 8000, 5432
- **Build fails**: Run `docker compose build --no-cache`

### PostgreSQL Issues
- **"pg_config not found"**: Add PostgreSQL bin folder to PATH
- **"database does not exist"**: Create database manually with `createdb ai_workflow`
- **Connection refused**: Ensure PostgreSQL service is running

### Node.js Issues
- **"npm not found"**: Install Node.js from https://nodejs.org/
- **Build errors**: Delete `node_modules` and run `npm install` again

---

## Demo Credentials

After seeding data:
- Email: `demo@example.com`
- Password: `demo123`

---

## Quick Reference Commands

```powershell
# Docker
docker compose up -d          # Start all services
docker compose down           # Stop all services
docker compose logs -f        # View logs
docker compose ps             # List running containers

# Local Backend (in backend folder with venv activated)
uvicorn app.main:app --reload # Start dev server
python scripts\seed_data.py   # Seed data
pytest                        # Run tests

# Local Frontend (in frontend folder)
npm run dev                   # Start dev server
npm run build                 # Build for production
npm run preview               # Preview production build
```
