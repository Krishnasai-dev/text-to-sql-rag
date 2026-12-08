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

    last_error = None
    for model_name in MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.0,
                ),
            )
            return clean_sql(response.text), retrieved_chunks
        except APIError as e:
            print(f"[Info] {model_name} unavailable ({e.code}), trying fallback model...")
            last_error = e

    raise last_error


if __name__ == "__main__":
    q = "Which students are short on attendance?"
    sql, ctx = english_to_sql(q)
    print("Question:", q)
    print("Retrieved Context Count:", len(ctx))
    print("Generated SQL:\n", sql)
    print("Results:", run_query(sql))
