@'
# Text-to-SQL RAG Explorer

A full-stack natural language database assistant built with **PostgreSQL**, **ChromaDB**, **Google Gemini**, **FastAPI**, and **React (Vite)**. Ask plain-English questions about `student_db`, inspect generated SQL and retrieved business rules, read an AI summary of the results, and teach new domain rules from the browser.

## Architecture & How It Works

```text
User Question (React UI)
       │
       ▼
FastAPI Backend (/ask)
       ├──► 1. ChromaDB RAG Retrieval (backend/rag.py + gemini-embedding-001)
       ├──► 2. SQL Generation (backend/llm_sql.py + Gemini)
       ├──► 3. Read-Only Safety Guardrail (backend/safety.py)
       ├──► 4. PostgreSQL Execution (backend/db.py)
       └──► 5. Plain-English Summarization (backend/llm_sql.py + Gemini)
**2 / 4 — Prerequisites, Env & Database Creation**
```powershell
@'

## Prerequisites
- **Python 3.11+**, **Node.js 20+**, **PostgreSQL 14+** (port `5432`), **Git**, and a **Google Gemini API Key**.

## Setup Guide

### Step 1: Clone & Set Up Python Virtual Environment
```powershell
git clone [https://github.com/Krishnasai-dev/text-to-sql-rag.git](https://github.com/Krishnasai-dev/text-to-sql-rag.git)
cd text-to-sql-rag
python -m venv backend\venv
.\backend\venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
**3 / 4 — SQL Schema & Seed Data**
```powershell
@'
```sql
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
**4 / 4 — Running Locally, API Reference & Git Push**
```powershell
@'

### Step 4: Run Backend & Frontend
Terminal Tab 1 (Backend):
```powershell
uvicorn main:app --app-dir backend --reload
