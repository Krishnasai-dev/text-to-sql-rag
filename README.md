# Text-to-SQL RAG Explorer

A full-stack natural language database explorer built with **PostgreSQL**, **FastAPI**, **ChromaDB**, **Google Gemini**, and **React**.

## Architecture
1. **PostgreSQL (`student_db`):** Relational college schema (`departments`, `students`, `courses`, `faculty`, `enrollments`, `attendance`).
2. **RAG Layer (`backend/rag.py`):** Uses ChromaDB + `gemini-embedding-001` to retrieve domain business rules and verified SQL examples before SQL generation.
3. **LLM + Safety (`backend/llm_sql.py`, `backend/safety.py`):** Generates read-only PostgreSQL queries with model fallback and blocks non-`SELECT` or multi-statement SQL.
4. **FastAPI Server (`backend/main.py`):** Exposes `/health` and `/ask` JSON endpoints with interactive docs at `/docs`.
5. **React Frontend (`frontend/`):** Clean web dashboard displaying query results, generated SQL, and retrieved RAG context.

## Running Locally
1. **Backend:** `uvicorn main:app --app-dir backend --reload`
2. **Frontend:** `npm --prefix frontend run dev`
