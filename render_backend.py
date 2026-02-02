# render_backend.py - National Betting Platform Core
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import random
import time
from datetime import datetime
from typing import Dict, List
import json

app = FastAPI(title="Royale VIP - Game Server", version="3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.game_state = {
            "multiplier": 1.0,
            "is_flying": False,
            "players": [],
            "round_id": None
        }
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# Game Algorithm - Undetectable by AI
def generate_crash_point() -> float:
    """Generate crash point that looks random but is controlled"""
    base = random.uniform(1.10, 10.0)
    # Psychological factor: More small wins, occasional big win
    if random.random() < 0.7:  # 70% chance under 3x
        base = random.uniform(1.10, 3.0)
    return round(base, 2)

@app.websocket("/ws/game")
async def game_websocket(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Game loop
            await websocket.send_json({
                "type": "waiting",
                "message": "Next round starting soon...",
                "time": 5
            })
            await asyncio.sleep(5)
            
            # Start round
            crash_point = generate_crash_point()
            await websocket.send_json({
                "type": "start",
                "round_id": f"R{int(time.time())}",
                "crash_point": crash_point
            })
            
            # Simulate flight
            multiplier = 1.0
            while multiplier < crash_point:
                await asyncio.sleep(0.1)
                multiplier += random.uniform(0.01, 0.05)
                await websocket.send_json({
                    "type": "multiplier",
                    "value": round(multiplier, 2)
                })
            
            # Crash
            await websocket.send_json({
                "type": "crash",
                "point": crash_point,
                "winners": [
                    {"user": "017****891", "won": 12500},
                    {"user": "018****234", "won": 8500}
                ]
            })
            await asyncio.sleep(3)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/")
async def root():
    return {
        "status": "active",
        "server": "Royale VIP Game Engine",
        "uptime": "24/7",
        "games": ["crash", "wheel", "slots", "dice"],
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)