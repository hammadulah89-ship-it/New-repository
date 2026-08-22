# ✦ NexusAI Studio OS — 13-Pillar Autonomous AI Operating System

An elite autonomous AI operating system that combines 13 master capabilities:
1. **ReAct Autonomous Tool-Calling Router**
2. **Python REPL Code Sandbox & Dynamic Matplotlib Plotter**
3. **Exact SymPy Deterministic Mathematical Calculator**
4. **Real-Time Verified Multi-Engine Web Crawler**
5. **Deep Research Multi-Hop Investigation & Executive Dossier Engine**
6. **Universal Document & PDF Processor (pdfplumber + table extraction)**
7. **Hybrid Semantic RAG Knowledge Base (SVD + BM25)**
8. **Persistent Long-Term Memory Vault & User Profile System**
9. **Multi-Model Brain Router (Flagship Reasoning, Coding & Turbo)**
10. **Multimodal Computer Vision & Image Understanding**
11. **Interactive Visual Canvas & Mermaid Diagram Engine**
12. **Integrated Audio & Speech Engine (TTS & STT)**
13. **Self-Verification Critic & Anti-Hallucination Guardrail**

---

## 🚀 Quick Start (Local Machine)

### Windows
Double-click `start_nexus.bat`.

### Mac / Linux
Run:
```bash
chmod +x start_nexus.sh
./start_nexus.sh
```

---

## 🌐 Deploy to Render.com (100% Free Live Cloud URL)

1. Upload all files from this folder to a GitHub repository.
2. In [Render.com](https://render.com), click **New Web Service** and connect your repository.
3. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python -m uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add Environment Variables in Render Dashboard:
   - `GROQ_API_KEY`: Enter your Groq API key (starts with `gsk_...`)
   - `GROQ_MODEL`: `openai/gpt-oss-120b`
5. Click **Create Web Service**!
