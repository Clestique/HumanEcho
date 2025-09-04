from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import time
from db import init_db
from routers import chat, sessions
from routers import stream
from routers import memories

app = FastAPI(title="Clestique Health Assistant API", version="0.1.0")

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

@app.middleware("http")
async def latency_middleware(request: Request, call_next):
	start_time = time.time()
	
	# Process the request
	response = await call_next(request)
	
	# Calculate latency
	latency = time.time() - start_time
	
	# Log latency to console
	print(f"🕐 Latency: {latency:.4f}s | {request.method} {request.url.path}")
	
	return response

@app.on_event("startup")
def on_startup() -> None:
	init_db()

app.include_router(sessions.router, prefix="/v1/sessions", tags=["sessions"])
app.include_router(chat.router, prefix="/v1/chat", tags=["chat"])
app.include_router(stream.router, prefix="/v1/chat", tags=["chat-stream"])
app.include_router(memories.router, prefix="/v1/memories", tags=["memories"])

@app.get("/health")
def health() -> dict:
	return {"status": "ok"}
