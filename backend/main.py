from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import game, game_ws, auth
from database import Base, engine

app = FastAPI()

# ✅ Allow frontend (Vite dev server) to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite default
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables
Base.metadata.create_all(bind=engine)

# REST endpoints
app.include_router(game.router)
app.include_router(auth.router)   # ✅ make sure auth endpoints are included

# WebSocket endpoints
app.include_router(game_ws.router, prefix="/ws")

@app.get("/")
def read_root():
    return {"message": "Checkers API is running!"}
