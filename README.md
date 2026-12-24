# ytmusic-sort

Hybrid Python CLI tool to classify and organize **1,000+ YouTube Music liked tracks** into language- and mood-based playlists using deterministic rules, **SQLite caching**, and a local **LLM (`qwen2.5:3b` via Ollama)** with safe dry-run workflows.

## Key Features
- **Hybrid Classification:** Deterministic rules + local Ollama LLM (`qwen2.5:3b`).
- **SQLite Caching:** Avoids redundant API calls and LLM runs.
- **Dry-Run & Sync:** Preview changes before updating live playlists via `ytmusicapi`.
- **Auth Helper:** Includes `refresh_auth.py` / `refresh_auth.bat` for local header refresh.

## Tech Stack
Python, `ytmusicapi`, SQLite, Ollama (`qwen2.5:3b`)

## Basic Usage
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install ytmusicapi requests openpyxl
ollama pull qwen2.5:3b

# Dry-run
python run.py

# Live sync
python run.py --sync
