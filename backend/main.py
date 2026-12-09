from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from db import run_query
from llm_sql import english_to_sql, summarize_results
from rag import add_knowledge, collection, ensure_indexed
from safety import validate_read_only_sql

app = FastAPI(
    title="Text-to-SQL RAG API",
    description="Ask questions about student_db in plain English using ChromaDB RAG + Gemini.",
    version="0.4.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, examples=["Which students are short on attendance?"])


class KnowledgeRequest(BaseModel):
    rule: str = Field(
        ...,
        min_length=5,
        examples=["Students scoring 85 marks or above in enrollments.marks achieve Distinction."],
    )
    example_sql: str | None = Field(
        default=None,
        examples=["SELECT s.name, c.course_name, e.marks FROM students s JOIN enrollments e ON s.student_id = e.student_id JOIN courses c ON e.course_id = c.course_id WHERE e.marks >= 85;"],
    )


@app.get("/health")
def health_check():
    ensure_indexed()
    rows = run_query("SELECT COUNT(*) AS student_count FROM students;")
    return {
        "status": "ok",
        "students_in_db": rows[0]["student_count"],
        "rag_rules_count": collection.count(),
    }


@app.post("/ask")
def ask_question(payload: AskRequest):
    try:
        raw_sql, retrieved_context = english_to_sql(payload.question)
        safe_sql = validate_read_only_sql(raw_sql)
        results = run_query(safe_sql)
        answer = summarize_results(payload.question, safe_sql, results)
        return {
            "question": payload.question,
            "answer": answer,
            "sql": safe_sql,
            "retrieved_context": retrieved_context,
            "row_count": len(results),
            "results": results,
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")


@app.post("/knowledge")
def create_knowledge_rule(payload: KnowledgeRequest):
    try:
        saved = add_knowledge(payload.rule, payload.example_sql)
        return {
            "status": "saved",
            "id": saved["id"],
            "text": saved["text"],
            "total_rules": saved["total_rules"],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save RAG rule: {str(e)}")
