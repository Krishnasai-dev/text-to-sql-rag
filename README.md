@'
# Text-to-SQL RAG Explorer

A full-stack natural language database assistant built with **PostgreSQL**, **ChromaDB**, **Google Gemini**, **FastAPI**, and **React (Vite)**. Ask plain-English questions about `student_db`, inspect generated SQL and retrieved business rules, read an AI summary of the results, and teach new domain rules directly from the browser.

## Architecture & How It Works

- **ChromaDB RAG Retrieval (`backend/rag.py`):** Embeds the user's question with `gemini-embedding-001` and retrieves the top matching schema notes, business rules, and SQL templates.
- **SQL Generation (`backend/llm_sql.py`):** Combines the PostgreSQL schema and retrieved RAG context to generate a `SELECT` query via Gemini (with automatic model fallback).
- **Read-Only Safety Guardrail (`backend/safety.py`):** Blocks non-`SELECT` or multi-statement SQL (`INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`).
- **PostgreSQL Execution (`backend/db.py`):** Runs the validated query against `student_db`.
- **Plain-English Summarization (`backend/llm_sql.py`):** Converts returned rows into a 1–2 sentence human-readable answer.

## Project Structure

- `backend/main.py` — FastAPI server (`/health`, `/ask`, `/knowledge`)
- `backend/rag.py` — ChromaDB vector store, Gemini embeddings & live rule ingestion
- `backend/llm_sql.py` — Text-to-SQL generator, fallback logic & result summarizer
- `backend/db.py` — PostgreSQL connection & query runner
- `backend/safety.py` — Read-only SQL validator
- `backend/requirements.txt` — Python dependencies
- `frontend/src/App.jsx` — React dashboard (search, AI answer, table, SQL/RAG inspector, add-rule form)
- `frontend/src/index.css` — Dark-mode styling
- `.env` — API keys & DB credentials (gitignored)

## Prerequisites

- Python 3.11+
- Node.js 20+ & npm
- PostgreSQL 14+ running locally on port `5432`
- Git
- Google Gemini API Key

## Setup Guide

### 1. Clone & Set Up Python Environment
    git clone https://github.com/Krishnasai-dev/text-to-sql-rag.git
    cd text-to-sql-rag
    python -m venv backend\venv
    .\backend\venv\Scripts\Activate.ps1
    pip install -r backend\requirements.txt

### 2. Configure `.env`
Create a `.env` file in the root folder:
    LLM_API_KEY=your_google_gemini_api_key
    DB_HOST=localhost
    DB_PORT=5432
    DB_NAME=student_db
    DB_USER=postgres
    DB_PASSWORD=your_postgres_password

### 3. Create & Seed PostgreSQL (`student_db`)
Run `psql -U postgres -c "CREATE DATABASE student_db;"`, connect via `psql -U postgres -d student_db`, and create the 6 tables:

    CREATE TABLE departments (
        department_id SERIAL PRIMARY KEY,
        name VARCHAR(50) NOT NULL UNIQUE
    );
    CREATE TABLE students (
        student_id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE NOT NULL,
        department_id INT REFERENCES departments(department_id),
        admission_year INT NOT NULL
    );
    CREATE TABLE courses (
        course_id SERIAL PRIMARY KEY,
        course_name VARCHAR(100) NOT NULL,
        credits INT NOT NULL,
        department_id INT REFERENCES departments(department_id)
    );
    CREATE TABLE faculty (
        faculty_id SERIAL PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(100) UNIQUE NOT NULL,
        department_id INT REFERENCES departments(department_id)
    );
    CREATE TABLE enrollments (
        enrollment_id SERIAL PRIMARY KEY,
        student_id INT REFERENCES students(student_id),
        course_id INT REFERENCES courses(course_id),
        marks NUMERIC(5,2),
        grade VARCHAR(5)
    );
    CREATE TABLE attendance (
        attendance_id SERIAL PRIMARY KEY,
        student_id INT REFERENCES students(student_id),
        course_id INT REFERENCES courses(course_id),
        classes_held INT NOT NULL,
        classes_attended INT NOT NULL
    );

    INSERT INTO departments (name) VALUES ('CSE'), ('ECE'), ('MECH'), ('CIVIL');
    INSERT INTO courses (course_name, credits, department_id) VALUES
    ('DBMS', 4, 1), ('OS', 4, 1), ('Data Structures', 4, 1),
    ('Digital Logic', 3, 2), ('Signals & Systems', 4, 2),
    ('Thermodynamics', 4, 3), ('Structural Analysis', 3, 4);

Populate `faculty`, `students`, `enrollments`, and `attendance` with your sample records.

### 4. Run Backend & Frontend
Terminal Tab 1 (Backend):
    uvicorn main:app --app-dir backend --reload

Terminal Tab 2 (Frontend):
    npm --prefix frontend install
    npm --prefix frontend run dev

Open `http://localhost:5173` (Swagger API docs: `http://127.0.0.1:8000/docs`).

## API Endpoints

- `GET /health` — DB connection status, student count, and ChromaDB rule count
- `POST /ask` — RAG retrieval, SQL generation, safety check, query execution & AI summary
- `POST /knowledge` — Embeds and persists a new domain rule into ChromaDB

## Push Changes to GitHub

    git status
    git add .
    git commit -m "Describe your changes"
    git push