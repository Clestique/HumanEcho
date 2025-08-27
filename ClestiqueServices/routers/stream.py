from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
from typing import Optional

from google import genai
from google.genai import types

from config import settings


router = APIRouter()


class LiveBridge:
    def __init__(self, websocket: WebSocket, mode: str = "none") -> None:
        self.websocket = websocket
        self.mode = mode
        self.client = genai.Client(
            http_options={"api_version": "v1beta"},
            api_key=(settings.gemini_api_key),
        )
        self.session = None
        self.audio_in_queue: asyncio.Queue[bytes] = asyncio.Queue()
        self.out_queue: asyncio.Queue[dict] = asyncio.Queue(maxsize=5)

        # Config for live connection
        voice_name = settings.gemini_live_voice
        self.config = types.LiveConnectConfig(
            response_modalities=["AUDIO"],
            media_resolution="MEDIA_RESOLUTION_MEDIUM",
            speech_config=types.SpeechConfig(
                language_code="en-US",
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_name)
                ),
            ),
        )

    async def client_to_model(self) -> None:
        try:
            while True:
                msg = await self.websocket.receive()
                if "text" in msg and msg["text"] is not None:
                    text = msg["text"]
                    # Convention: if client sends plain text, forward as input and end_of_turn
                    await self.session.send(input=text, end_of_turn=True)
                elif "bytes" in msg and msg["bytes"] is not None:
                    data: bytes = msg["bytes"]
                    # Convention: raw binary frames are audio/pcm chunks at 16k mono
                    await self.session.send(input={"data": data, "mime_type": "audio/pcm"})
        except WebSocketDisconnect:
            pass
        except Exception:
            # On any error, close model side to prevent leaks
            try:
                await self.session.close()
            except Exception:
                pass

    async def model_to_client(self) -> None:
        try:
            while True:
                turn = self.session.receive()
                async for response in turn:
                    if response.data:
                        # Send audio bytes to client as binary
                        await self.websocket.send_bytes(response.data)
                    if response.text:
                        await self.websocket.send_text(response.text)
        except WebSocketDisconnect:
            pass
        except Exception:
            # Ignore and let outer context handle
            pass

    async def run(self) -> None:
        async with (
            self.client.aio.live.connect(model=(settings.gemini_live_model_name or "models/gemini-2.5-flash-live-preview"), config=self.config) as session,
            asyncio.TaskGroup() as tg,
        ):
            self.session = session
            tg.create_task(self.client_to_model())
            tg.create_task(self.model_to_client())


@router.websocket("/ws")
async def websocket_stream(websocket: WebSocket, mode: Optional[str] = None):
    await websocket.accept()
    bridge = LiveBridge(websocket, mode or "none")
    try:
        await bridge.run()
    finally:
        await websocket.close()


