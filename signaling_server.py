# signaling_server.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import time

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

rooms = {}  # {room_id: {"a": {"ip": x, "port": y}, "b": {...}, "time": t}}

@app.get("/join/{room_id}")
def join(room_id: str, ip: str = "", port: int = 0):
    """加入房间，返回对端信息"""
    if room_id not in rooms:
        rooms[room_id] = {"a": None, "b": None, "time": time.time()}
    
    room = rooms[room_id]
    
    if room["a"] is None:
        room["a"] = {"ip": ip, "port": port}
        return {"role": "a", "peer": None}
    elif room["b"] is None:
        room["b"] = {"ip": ip, "port": port}
        # B来了，把A的地址告诉B，把B的地址也存下给A
        result = {"role": "b", "peer": room["a"]}
        return result
    else:
        return {"role": "full", "peer": None}

@app.get("/poll/{room_id}")
def poll(room_id: str, role: str = "a"):
    """轮询等待对端"""
    if room_id not in rooms:
        return {"peer": None}
    
    room = rooms[room_id]
    if role == "a" and room["b"]:
        return {"peer": room["b"]}
    elif role == "b" and room["a"]:
        return {"peer": room["a"]}
    return {"peer": None}

@app.get("/")
def index():
    return {"status": "ok", "rooms": len(rooms)}
