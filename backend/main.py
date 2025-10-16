import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import game, game_ws, auth
from database import Base, engine

app = FastAPI(
    title="Checkers Game API",
    description="A multiplayer checkers game with real-time WebSocket communication",
    version="1.0.0"
)

# Get CORS origins from environment variable or use defaults
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:5174,http://localhost:5175,http://localhost:5176").split(",")

# Add production origins based on deployment
if os.getenv("NODE_ENV") == "production":
    # Add Azure Container Instances origins
    cors_origins.extend([
        "https://*.azurecontainer.io",
        "http://*.azurecontainer.io"
    ])
    # Add AWS ALB origins
    cors_origins.extend([
        "https://*.amazonaws.com",
        "http://*.amazonaws.com"
    ])

# ✅ Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables
Base.metadata.create_all(bind=engine)

# REST endpoints
app.include_router(game.router)
app.include_router(auth.router)   # ✅ make sure auth endpoints are included

# Health check endpoints (for load balancers)
@app.get("/health")
async def health_check():
    """Simple health check endpoint"""
    return {"status": "healthy", "service": "checkers-backend"}

# WebSocket endpoints
app.include_router(game_ws.router, prefix="/ws")

@app.get("/")
def read_root():
    return {"message": "Checkers API is running!"}
