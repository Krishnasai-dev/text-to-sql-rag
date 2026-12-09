import json
import os
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from db import get_schema_summary, run_query
from rag import retrieve_context

load_dotenv()

client = genai.Client(api_key=os.getenv("LLM_API_KEY"))
MODELS = [
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-4-hydrogen",
]


def clean_sql(raw_text: str) -> str:
    cleaned = re.sub(r"^```(?:sql)?\s*|\s*```$", "", raw_text.strip(), flags=re.IGNORECASE)
    return cleaned.strip()


def _generate_with_fallback(prompt: str, system_instruction: str, temperature: float = 0.0) -> str:
    last_error = None
    for model_name in MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                ),
            )
            return response.text.strip()
        except APIError as e:
            print(f"[Info] {model_name} unavailable ({e.code}), trying fallback model...")
            last_error = e
    raise last_error


def english_to_sql(question: str) -> tuple[str, list[str]]:
    schema = get_schema_summary()
    retrieved_chunks = retrieve_context(question, top_k=4)
    rag_context = "\n\n".join(f"- {chunk}" for chunk in retrieved_chunks)

    system_instruction = (
        "You are a PostgreSQL expert. Convert the user's plain-English question into a single, "
        "valid PostgreSQL SELECT query using ONLY the tables and columns provided in the schema.\n"
        "Rules:\n"
        "- Output ONLY the raw SQL query. No explanations, no markdown formatting, no comments.\n"
        "- Follow the business rules and SQL patterns in the Retrieved RAG Context when relevant.\n"
        "- Use JOINs accurately based on matching *_id foreign keys.\n"
        "- Never write INSERT, UPDATE, DELETE, DROP, or ALTER statements."
    )
    prompt = (
        f"Database Schema:\n{schema}\n\n"
        f"Retrieved RAG Context (Business Rules & Similar Examples):\n{rag_context}\n\n"
        f"Question: {question}"
    )

    raw_sql = _generate_with_fallback(prompt, system_instruction, temperature=0.0)
    return clean_sql(raw_sql), retrieved_chunks


def summarize_results(question: str, sql: str, results: list[dict]) -> str:
    if not results:
        return "No matching records were found in the database for your question."

    preview_rows = results[:25]
    rows_json = json.dumps(preview_rows, default=str)

    system_instruction = (
        "You are a helpful data assistant for a college database. "
        "Answer the user's question in 1 to 2 clear, direct sentences using ONLY the provided SQL query results. "
        "Include key names and exact numbers/percentages. Do not mention JSON or SQL syntax."
    )
    prompt = (
        f"User Question: {question}\n"
        f"Total Rows Returned: {len(results)}\n"
        f"Query Results (up to 25 rows): {rows_json}"
    )
    return _generate_with_fallback(prompt, system_instruction, temperature=0.2)
