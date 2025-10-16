# Docker & Docker Compose for Checkers

This document explains how to build and run the Checkers backend and frontend using Docker and Docker Compose.

## Prerequisites
- Docker and Docker Compose installed on your machine
- At least 2GB of available RAM
- Ports 8000 and 5175 available

## Quick Start

### Development Mode (with hot reload)
```powershell
# Navigate to the Checkers directory
cd C:\Users\welde\Desktop\app\Checkers

# Build and start services in development mode
docker compose up --build

# Or run in background
docker compose up --build -d
```

### Production Mode (optimized)
```powershell
# Use the production compose file
docker compose -f docker-compose.prod.yml up --build

# Or run in background
docker compose -f docker-compose.prod.yml up --build -d
```

## Access the Application
- **Frontend**: http://localhost:5175/
- **Backend API**: http://localhost:8000/
- **Backend Docs**: http://localhost:8000/docs

## Useful Commands

### View logs
```powershell
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f frontend
```

### Stop services
```powershell
docker compose down

# Remove volumes too
docker compose down -v
```

### Rebuild specific service
```powershell
docker compose build backend
docker compose build frontend
```

### Run commands in containers
```powershell
# Access backend shell
docker compose exec backend bash

# Run backend tests (if available)
docker compose exec backend python -m pytest
```

## Development Notes
- **Backend**: Runs with volume mount for live code changes in development mode
- **Frontend**: Built using multi-stage Docker build (Node.js → nginx)
- **Database**: SQLite file is created automatically in the backend container
- **CORS**: Configured to allow frontend on port 5175

## Troubleshooting

### Port conflicts
If ports are in use, edit `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Change 8000 to 8001
  - "5176:80"    # Change 5175 to 5176
```

### Build failures
```powershell
# Clean build (no cache)
docker compose build --no-cache

# Remove all containers and rebuild
docker compose down
docker system prune -f
docker compose up --build
```

### Network issues
```powershell
# Check if containers can communicate
docker compose exec frontend ping backend
```

### View container status
```powershell
docker compose ps
docker compose top
```

## File Structure
```
Checkers/
├── backend/
│   ├── Dockerfile          # Backend container definition
│   ├── .dockerignore       # Files to exclude from build
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── Dockerfile          # Frontend container definition
│   ├── .dockerignore       # Files to exclude from build
│   ├── nginx.conf          # Nginx configuration
│   └── package.json        # Node.js dependencies
├── docker-compose.yml      # Development orchestration
├── docker-compose.prod.yml # Production orchestration
└── README_DOCKER.md       # This file
```
