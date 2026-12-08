import os
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError
from db import get_schema_summary, run_query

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


def english_to_sql(question: str) -> str:
    schema = get_schema_summary()
    system_instruction = (
        "You are a PostgreSQL expert. Convert the user's plain-English question into a single, "
        "valid PostgreSQL SELECT query using ONLY the tables and columns provided in the schema.\n"
        "Rules:\n"
        "- Output ONLY the raw SQL query. No explanations, no markdown formatting, no comments.\n"
        "- Use JOINs accurately based on matching *_id foreign keys.\n"
        "- Never write INSERT, UPDATE, DELETE, DROP, or ALTER statements."
    )
    prompt = f"Database Schema:\n{schema}\n\nQuestion: {question}"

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
            return clean_sql(response.text)
        except APIError as e:
            print(f"[Info] {model_name} unavailable ({e.code}), trying fallback model...")
            last_error = e

    raise last_error


def ask_database(question: str):
    print(f"\nQuestion: {question}")
    sql = english_to_sql(question)
    print(f"Generated SQL:\n{sql}")
    results = run_query(sql)
    print("Results:")
    for row in results:
        print(" ", row)
    return results


if __name__ == "__main__":
    test_questions = [
        "List all students in the CSE department.",
        "Who got the highest marks in DBMS?",
        "Which students have attendance below 75 percent?",
    ]
    for q in test_questions:
        ask_database(q)
