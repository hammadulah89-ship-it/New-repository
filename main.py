"""
NexusAI Studio - Master Production FastAPI Server (All 13 Pillars Implemented).
"""

import os
import sys
import time
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import GROQ_API_KEY, GROQ_MODEL, HOST, PORT
from agent.orchestrator import ReActAgent
from tools.code_sandbox import PythonCodeSandbox

app = FastAPI(
    title="NexusAI Studio — 13-Pillar Autonomous Agentic Operating System",
    description="Tool-Calling ReAct Agent, Code Sandbox, Math Solver, Deep Research, Universal RAG, Vision & Diagrams",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Core singletons
agent = ReActAgent()
direct_sandbox = PythonCodeSandbox()
conversations: Dict[str, List[Dict[str, Any]]] = {}

class AgentRunRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=4000)
    session_id: Optional[str] = None
    has_attachments: Optional[bool] = False
    attached_doc_id: Optional[str] = None
    has_image: Optional[bool] = False
    image_metadata: Optional[Dict[str, Any]] = None
    selected_model: Optional[str] = "auto" # "auto", "openai/gpt-oss-120b", "qwen/qwen3.6-27b", "groq/compound"

class CodeExecuteRequest(BaseModel):
    code: str

class DeepResearchRequest(BaseModel):
    topic: str

class MemoryRequest(BaseModel):
    key: str
    value: str
    category: Optional[str] = "general"

@app.get("/api/status")
def get_status():
    return {
        "status": "online",
        "system": "NexusAI 13-Pillar Master OS v3.0",
        "default_model": GROQ_MODEL,
        "active_pillars": [
            "1. ReAct Autonomous Router",
            "2. Python REPL Sandbox (numpy, pandas, matplotlib)",
            "3. Exact SymPy Deterministic Calculator",
            "4. Real-Time Multi-Source Web Crawler",
            "5. Deep Research Multi-Hop Engine",
            "6. Universal Document Processor (PDF/DOCX/CSV/XLSX)",
            "7. Hybrid Semantic RAG (SVD + BM25)",
            "8. Persistent Long-Term Memory Vault",
            "9. Multi-Model Brain Router (120B / 27B / Flash)",
            "10. Vision & Multimodal Image Analyzer",
            "11. Interactive Canvas & Mermaid Diagram Engine",
            "12. Integrated Speech & Audio Engine",
            "13. Self-Verification Critic & Guardrail"
        ],
        "active_sessions": len(conversations),
        "total_memories": len(agent.memory_vault.memories),
        "indexed_documents": len(agent.rag_engine.documents)
    }

@app.post("/api/agent/run")
async def run_agent(req: AgentRunRequest):
    query = req.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    session_id = req.session_id or f"sess_{int(time.time()*1000)}"
    if session_id not in conversations:
        conversations[session_id] = []

    history = [{"role": m["role"], "content": m["content"]} for m in conversations[session_id][-10:]]

    result = await agent.run(
        query=query,
        conversation_history=history,
        has_attachments=bool(req.has_attachments),
        attached_doc_id=req.attached_doc_id,
        image_metadata=req.image_metadata if req.has_image else None,
        selected_model=req.selected_model if req.selected_model != "auto" else None
    )

    conversations[session_id].append({"role": "user", "content": query})
    conversations[session_id].append({
        "role": "assistant",
        "content": result["answer"],
        "intent": result["intent"],
        "active_model": result.get("active_model"),
        "tool_steps": result["tool_steps"],
        "images": result["images"],
        "sources": result["sources"],
        "verification": result["verification"]
    })

    return {
        "session_id": session_id,
        "query": query,
        "answer": result["answer"],
        "intent": result["intent"],
        "active_model": result.get("active_model"),
        "tool_steps": result["tool_steps"],
        "images": result["images"],
        "sources": result["sources"],
        "dossier_data": result.get("dossier_data"),
        "verification": result.get("verification"),
        "model_used": result["model_used"],
        "latency_ms": result["latency_ms"]
    }

@app.post("/api/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process PDF, DOCX, CSV, Excel, TXT file into RAG index."""
    try:
        contents = await file.read()
        parsed = agent.doc_processor.process_file(filename=file.filename, file_bytes=contents)
        
        agent.rag_engine.add_document(
            doc_id=parsed["file_id"],
            doc_name=parsed["filename"],
            content=parsed["content"],
            metadata=parsed["metadata"]
        )

        return {
            "status": "success",
            "file_id": parsed["file_id"],
            "filename": parsed["filename"],
            "metadata": parsed["metadata"],
            "df_preview": parsed.get("df_preview"),
            "chunks_count": len([c for c in agent.rag_engine.chunks if c.doc_id == parsed["file_id"]])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")

@app.post("/api/upload/image")
async def upload_image(file: UploadFile = File(...)):
    """Upload and analyze an image (Pillar 10: Vision)."""
    try:
        contents = await file.read()
        analysis = agent.vision_analyzer.analyze_image(filename=file.filename, image_bytes=contents)
        return {
            "status": "success",
            "image": analysis
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image analysis error: {str(e)}")

@app.get("/api/documents")
def list_documents():
    return {
        "documents": [
            {
                "doc_id": doc["doc_id"],
                "doc_name": doc["doc_name"],
                "metadata": doc["metadata"],
                "added_at": doc["added_at"]
            }
            for doc in agent.rag_engine.documents.values()
        ],
        "total_chunks": len(agent.rag_engine.chunks)
    }

@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: str):
    success = agent.rag_engine.remove_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"status": "success", "message": f"Removed document: {doc_id}"}

@app.post("/api/deep_research")
async def trigger_deep_research(req: DeepResearchRequest):
    topic = req.topic.strip()
    if not topic:
        raise HTTPException(status_code=400, detail="Topic cannot be empty")
    return await agent.deep_research.execute_dossier_investigation(topic)

@app.post("/api/sandbox/execute")
def execute_code(req: CodeExecuteRequest):
    return direct_sandbox.execute(req.code)

@app.get("/api/memory")
def get_memories():
    return {"memories": agent.memory_vault.recall()}

@app.post("/api/memory")
def add_memory(req: MemoryRequest):
    return agent.memory_vault.remember(req.key, req.value, req.category or "general")

@app.delete("/api/memory/{key}")
def delete_memory(key: str):
    success = agent.memory_vault.forget(key)
    if not success:
        raise HTTPException(status_code=404, detail="Memory key not found")
    return {"status": "success", "message": f"Forgotten: {key}"}

@app.get("/api/sessions")
def list_sessions():
    sessions_list = []
    for sid, msgs in conversations.items():
        title = msgs[0]["content"][:40] if msgs else "New Conversation"
        sessions_list.append({
            "session_id": sid,
            "title": title,
            "message_count": len(msgs)
        })
    return {"sessions": sessions_list}

@app.get("/api/sessions/{session_id}")
def get_session_history(session_id: str):
    if session_id not in conversations:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"session_id": session_id, "messages": conversations[session_id]}

@app.delete("/api/sessions/{session_id}")
def delete_session(session_id: str):
    if session_id in conversations:
        del conversations[session_id]
        return {"status": "success", "message": "Session deleted"}
    raise HTTPException(status_code=404, detail="Session not found")

# Static files mount
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def serve_index():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return JSONResponse(content={"message": "NexusAI Studio API is running"})
