# PowerShell script to setup and run the AI Workflow Platform locally

param(
    [Parameter()]
    [ValidateSet("docker", "local")]
    [string]$Mode = "docker",
    
    [string]$DbPassword = "postgres"
)

function Write-Header($text) {
    Write-Host "`n========================================" -ForegroundColor Cyan
    Write-Host "  $text" -ForegroundColor Cyan
    Write-Host "========================================`n" -ForegroundColor Cyan
}

function Write-Success($text) {
    Write-Host "✓ $text" -ForegroundColor Green
}

function Write-Error($text) {
    Write-Host "✗ $text" -ForegroundColor Red
}

function Write-Info($text) {
    Write-Host "→ $text" -ForegroundColor Yellow
}

# Get project root
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$BackendPath = Join-Path $ProjectRoot "backend"
$FrontendPath = Join-Path $ProjectRoot "frontend"

Write-Header "AI Workflow Platform Setup"
Write-Info "Project root: $ProjectRoot"
Write-Info "Mode: $Mode"

if ($Mode -eq "docker") {
    Write-Header "Docker Mode"
    
    # Check if Docker is installed
    try {
        $dockerVersion = docker --version
        Write-Success "Docker found: $dockerVersion"
    } catch {
        Write-Error "Docker not found! Please install Docker Desktop from https://www.docker.com/products/docker-desktop"
        exit 1
    }
    
    # Check if Docker is running
    try {
        docker info > $null 2>&1
        Write-Success "Docker is running"
    } catch {
        Write-Error "Docker is not running! Please start Docker Desktop."
        exit 1
    }
    
    Write-Info "Starting services with Docker Compose..."
    docker compose up -d
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Services started successfully!"
        Write-Info "Waiting for database to be ready..."
        Start-Sleep -Seconds 5
        
        Write-Info "Seeding database with sample data..."
        docker compose exec backend python scripts/seed_data.py
        
        Write-Header "Setup Complete!"
        Write-Info "Access your application at:"
        Write-Success "Frontend: http://localhost"
        Write-Success "API Docs: http://localhost/api/docs"
        Write-Success "Backend API: http://localhost/api/v1"
        Write-Info ""
        Write-Info "Demo login credentials:"
        Write-Info "  Email: demo@example.com"
        Write-Info "  Password: demo123"
    } else {
        Write-Error "Failed to start services. Check logs with: docker compose logs"
        exit 1
    }
} 
else {
    Write-Header "Local Development Mode"
    
    # Check Python
    try {
        $pythonVersion = python --version
        Write-Success "Python found: $pythonVersion"
    } catch {
        Write-Error "Python not found! Please install Python 3.11+ from https://python.org"
        exit 1
    }
    
    # Check Node.js
    try {
        $nodeVersion = node --version
        Write-Success "Node.js found: $nodeVersion"
    } catch {
        Write-Error "Node.js not found! Please install Node.js 20+ from https://nodejs.org"
        exit 1
    }
    
    # Setup Backend
    Write-Header "Setting up Backend"
    Set-Location $BackendPath
    
    if (-not (Test-Path "venv")) {
        Write-Info "Creating Python virtual environment..."
        python -m venv venv
    }
    
    Write-Info "Activating virtual environment..."
    .\venv\Scripts\activate
    
    Write-Info "Installing Python dependencies..."
    pip install -r requirements-local.txt
    
    # Set environment variables
    $env:DATABASE_URL = "postgresql://postgres:$DbPassword@localhost:5432/ai_workflow"
    $env:SECRET_KEY = "local-dev-secret-key-change-in-production-min-32-chars"
    $env:ALGORITHM = "HS256"
    $env:ACCESS_TOKEN_EXPIRE_MINUTES = "30"
    $env:OPENAI_MODEL = "gpt-4"
    $env:FRONTEND_URL = "http://localhost:5173"
    
    Write-Info "Environment variables set. Starting backend server..."
    Write-Success "Backend will be available at http://localhost:8000"
    
    # Start backend in new window
    Start-Process powershell -ArgumentList "-Command", "cd '$BackendPath'; .\venv\Scripts\activate; uvicorn app.main:app --reload --port 8000"
    
    # Setup Frontend
    Write-Header "Setting up Frontend"
    Set-Location $FrontendPath
    
    if (-not (Test-Path "node_modules")) {
        Write-Info "Installing npm packages..."
        npm install
    }
    
    Write-Info "Starting frontend development server..."
    Write-Success "Frontend will be available at http://localhost:5173"
    
    # Start frontend in new window
    Start-Process powershell -ArgumentList "-Command", "cd '$FrontendPath'; npm run dev"
    
    Write-Header "Setup Complete!"
    Write-Info "Services starting in separate windows..."
    Write-Info ""
    Write-Info "Once servers are ready:"
    Write-Success "Frontend: http://localhost:5173"
    Write-Success "API Docs: http://localhost:8000/docs"
    Write-Info ""
    Write-Info "Next steps:"
    Write-Info "1. Create database 'ai_workflow' in PostgreSQL if not exists"
    Write-Info "2. Run seed script: cd backend; .\venv\Scripts\activate; python scripts\seed_data.py"
    Write-Info ""
    Write-Info "Demo login:"
    Write-Info "  Email: demo@example.com"
    Write-Info "  Password: demo123"
}
