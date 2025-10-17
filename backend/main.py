import os
import mimetypes
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from routers import game, game_ws, auth
from database import Base, engine

# Set up proper MIME types for JavaScript modules
mimetypes.add_type('application/javascript', '.js')
mimetypes.add_type('application/javascript', '.mjs')
mimetypes.add_type('text/css', '.css')

app = FastAPI(
    title="Checkers Game API",
    description="A multiplayer checkers game with real-time WebSocket communication",
    version="1.0.0"
)

# Get CORS origins from environment variable or use defaults
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:5174,http://localhost:5175,http://localhost:5176").split(",")

# Add production origins based on deployment
if os.getenv("NODE_ENV") == "production":
    # Add common production origins
    cors_origins.extend([
        "https://*.railway.app",
        "https://*.render.com", 
        "https://*.vercel.app",
        "https://*.netlify.app",
        "https://*.azurecontainer.io",
        "http://*.azurecontainer.io",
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

# Serve static files (frontend) in production
if os.path.exists("static"):
    # Mount assets folder first for specific handling
    app.mount("/assets", StaticFiles(directory="static/assets"), name="assets")
    
    @app.get("/")
    async def read_index():
        return FileResponse('static/index.html', media_type='text/html')
    
    # Catch-all route for SPA (Single Page Application)
    @app.get("/{full_path:path}")
    async def catch_all(full_path: str):
        # Don't serve static files for API routes
        if full_path.startswith(("api/", "ws/", "docs", "health", "assets/")):
            return {"error": "Not found"}
        
        # Check if it's a static file request
        file_path = f"static/{full_path}"
        if os.path.exists(file_path):
            if full_path.endswith('.js'):
                return FileResponse(file_path, media_type='application/javascript')
            elif full_path.endswith('.css'):
                return FileResponse(file_path, media_type='text/css')
            elif full_path.endswith('.html'):
                return FileResponse(file_path, media_type='text/html')
            elif full_path.endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico')):
                return FileResponse(file_path)
            else:
                return FileResponse(file_path)
        
        # Default to index.html for SPA routing
        return FileResponse('static/index.html', media_type='text/html')
else:
    @app.get("/")
    def read_root():
        return {"message": "Checkers API is running!"}
