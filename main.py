
import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .db import connect, init_db
from .provider import chat as provider_chat

BASE = Path(__file__).resolve().parents[2]
FRONTEND = BASE / "frontend"
load_dotenv(Path(__file__).resolve().parents[1] / ".env")
init_db()

app = FastAPI(title="THUDUNA AI API", version="2.0.0")
app.mount("/assets", StaticFiles(directory=FRONTEND / "assets"), name="assets")

class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=12000)
    session_id: int | None = None

class MemoryIn(BaseModel):
    content: str = Field(min_length=1, max_length=5000)
    tags: str = ""

class MCPIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    endpoint: str = Field(min_length=1, max_length=500)

@app.get("/")
def home():
    return FileResponse(FRONTEND / "index.html")

@app.get("/api/health")
def health():
    return {"ok": True, "product": "THUDUNA AI", "version": "2.0.0"}

@app.get("/api/config")
def config():
    return {
        "provider_configured": bool(os.getenv("AI_BASE_URL") and os.getenv("AI_API_KEY") and os.getenv("AI_MODEL")),
        "model": os.getenv("AI_MODEL") or "Not configured",
        "runtime": "provider-adapter",
        "hermes_runtime_connected": False
    }

@app.get("/api/sessions")
def sessions():
    with connect() as db:
        rows = db.execute("SELECT * FROM sessions ORDER BY id DESC LIMIT 50").fetchall()
    return [dict(x) for x in rows]

@app.post("/api/chat")
def send_chat(data: ChatIn):
    with connect() as db:
        sid = data.session_id
        if sid is None:
            cur = db.execute("INSERT INTO sessions(title) VALUES(?)", (data.message[:60],))
            sid = cur.lastrowid
        history = db.execute(
            "SELECT role, content FROM messages WHERE session_id=? ORDER BY id DESC LIMIT 20",
            (sid,)
        ).fetchall()
        db.execute("INSERT INTO messages(session_id, role, content) VALUES(?,?,?)",
                   (sid, "user", data.message))
        messages = [{"role": "system", "content": "You are THUDUNA AI, a helpful assistant. Be clear about actions you cannot execute."}]
        messages += [{"role": x["role"], "content": x["content"]} for x in reversed(history)]
        messages += [{"role": "user", "content": data.message}]
        try:
            answer = provider_chat(messages)
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=502, detail=str(e))
        db.execute("INSERT INTO messages(session_id, role, content) VALUES(?,?,?)",
                   (sid, "assistant", answer))
    return {"session_id": sid, "answer": answer}

@app.get("/api/sessions/{session_id}/messages")
def session_messages(session_id: int):
    with connect() as db:
        rows = db.execute("SELECT role, content, created_at FROM messages WHERE session_id=? ORDER BY id",
                          (session_id,)).fetchall()
    return [dict(x) for x in rows]

@app.get("/api/memories")
def memories():
    with connect() as db:
        rows = db.execute("SELECT * FROM memories ORDER BY id DESC").fetchall()
    return [dict(x) for x in rows]

@app.post("/api/memories")
def add_memory(data: MemoryIn):
    with connect() as db:
        cur = db.execute("INSERT INTO memories(content,tags) VALUES(?,?)", (data.content, data.tags))
        return {"id": cur.lastrowid, "saved": True}

@app.delete("/api/memories/{memory_id}")
def delete_memory(memory_id: int):
    with connect() as db:
        db.execute("DELETE FROM memories WHERE id=?", (memory_id,))
    return {"deleted": True}

@app.get("/api/skills")
def skills():
    return [
      {"name":"research","description":"Research and summarize sources","status":"catalog-only"},
      {"name":"developer","description":"Software engineering workflow","status":"catalog-only"},
      {"name":"data-analysis","description":"Analyze structured data","status":"catalog-only"},
      {"name":"marketing","description":"Marketing planning and content","status":"catalog-only"}
    ]

@app.get("/api/tools")
def tools():
    return [
      {"name":"web_search","group":"Research","status":"requires-Hermes-integration"},
      {"name":"terminal","group":"Execution","status":"disabled-until-sandboxed"},
      {"name":"browser","group":"Execution","status":"requires-Hermes-integration"},
      {"name":"filesystem","group":"Files","status":"requires-permission-layer"}
    ]

@app.get("/api/agents")
def agents():
    return [
      {"name":"Orchestrator","role":"Routes tasks","status":"profile-only"},
      {"name":"Research Agent","role":"Research and synthesis","status":"profile-only"},
      {"name":"Developer Agent","role":"Code analysis and development","status":"profile-only"},
      {"name":"Data Agent","role":"Data analysis","status":"profile-only"}
    ]

@app.get("/api/mcp")
def list_mcp():
    with connect() as db:
        rows = db.execute("SELECT * FROM mcp_servers ORDER BY id DESC").fetchall()
    return [dict(x) for x in rows]

@app.post("/api/mcp")
def add_mcp(data: MCPIn):
    # Registry only: does not connect or execute an MCP server.
    with connect() as db:
        cur = db.execute("INSERT INTO mcp_servers(name,endpoint,enabled) VALUES(?,?,0)",
                         (data.name, data.endpoint))
    return {"id": cur.lastrowid, "registered": True, "enabled": False}
