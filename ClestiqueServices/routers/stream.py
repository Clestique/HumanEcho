from fastapi import APIRouter, WebSocket, WebSocketDisconnect


router = APIRouter()


@router.websocket("/stream")
async def chat_stream(websocket: WebSocket):
	# Accept connection and simply log all incoming data
	await websocket.accept()
	print(f"[WS] Client connected: {websocket.client}, {websocket.client_state}, {websocket.headers}, {websocket.scope}, {websocket.identity}")
	try:
		while True:
			message = await websocket.receive()
			type_ = message.get("type")
			if type_ == "websocket.disconnect":
				print("[WS] Client disconnected")
				break
			# Log text frames
			if message.get("text") is not None:
				print(f"[WS TEXT] {message['text']}")
				continue
			# Log binary frames (length only)
			if message.get("bytes") is not None:
				print(f"[WS BYTES] {len(message['bytes'])} bytes")
				continue
			# Fallback for any other structure
			print(f"[WS UNKNOWN] {message}")
	except WebSocketDisconnect:
		print("[WS] Client disconnected (exception)")
		return

