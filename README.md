@'
# Text-to-SQL RAG Explorer

A full-stack natural language database assistant built with **PostgreSQL**, **ChromaDB**, **Google Gemini**, **FastAPI**, and **React (Vite)**. Ask plain-English questions about a relational college database (`student_db`), inspect the generated PostgreSQL query and retrieved business rules, read a plain-English AI summary of the results, and teach the system new domain rules directly from the browser.

---

## Table of Contents
1. [Architecture & How It Works](#architecture--how-it-works)
2. [Project Structure](#project-structure)
3. [Database Schema (`student_db`)](#database-schema-student_db)
4. [Prerequisites](#prerequisites)
5. [Step-by-Step Setup Guide](#step-by-step-setup-guide)
   - [Step 1: Clone Repository & Set Up Python Virtual Environment](#step-1-clone-repository--set-up-python-virtual-environment)
   - [Step 2: Configure Environment Variables (`.env`)](#step-2-configure-environment-variables-env)
   - [Step 3: Create & Seed PostgreSQL Database (`student_db`)](#step-3-create--seed-postgresql-database-student_db)
   - [Step 4: Install & Run the FastAPI Backend](#step-4-install--run-the-fastapi-backend)
   - [Step 5: Install & Run the React Frontend](#step-5-install--run-the-react-frontend)
6. [Using the Application](#using-the-application)
7. [API Endpoints Reference](#api-endpoints-reference)
8. [Git Workflow Reference](#git-workflow-reference)

---

## Architecture & How It Works

```text
User Question (React UI)
       │
       ▼
FastAPI Backend (/ask)
       │
       ├──► 1. ChromaDB RAG Retrieval (backend/rag.py + gemini-embedding-001)
       │       Fetches top matching schema notes, college rules & SQL templates
       │
       ├──► 2. SQL Generation (backend/llm_sql.py + Gemini)
       │       Combines PostgreSQL schema + RAG context -> generates SELECT query
       │
       ├──► 3. Read-Only Safety Guardrail (backend/safety.py)
       │       Blocks non-SELECT or multi-statement queries (INSERT/UPDATE/DELETE/DROP)
       │
       ├──► 4. PostgreSQL Execution (backend/db.py)
       │       Runs validated query against student_db
       │
       └──► 5. Plain-English Summarization (backend/llm_sql.py + Gemini)
               Converts returned rows into a 1–2 sentence human-readable answer
