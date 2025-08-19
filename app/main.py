from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .db import init_db
from .services.vectorstore import init_vectorstore
from .routers import chat, sessions
from .routers import memories

app = FastAPI(title="Clestique Health Assistant API", version="0.1.0")

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

@app.on_event("startup")
def on_startup() -> None:
	# Initialize vector store and database
	init_vectorstore(settings)
	init_db()

app.include_router(sessions.router, prefix="/v1/sessions", tags=["sessions"])
app.include_router(chat.router, prefix="/v1/chat", tags=["chat"])
app.include_router(memories.router, prefix="/v1/memories", tags=["memories"])

@app.get("/health")
def health() -> dict:
	return {"status": "ok"}
