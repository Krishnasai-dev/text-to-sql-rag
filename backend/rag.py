import os
import uuid
import chromadb
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

gemini_client = genai.Client(
    api_key=os.getenv("LLM_API_KEY"),
    http_options=types.HttpOptions(timeout=15000),
)


class GeminiEmbeddingFunction(EmbeddingFunction[Documents]):
    def __init__(self):
        pass

    def __call__(self, input: Documents) -> Embeddings:
        response = gemini_client.models.embed_content(
            model="gemini-embedding-001",
            contents=list(input),
        )
        return [emb.values for emb in response.embeddings]

    @staticmethod
    def name() -> str:
        return "gemini-embedding-001"


CHROMA_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")
client = chromadb.PersistentClient(path=CHROMA_DIR)
collection = client.get_or_create_collection(
    name="student_sql_rag",
    embedding_function=GeminiEmbeddingFunction(),
)

KNOWLEDGE_DOCS = [
    {
        "id": "schema_departments_students",
        "text": (
            "Table departments(department_id, name): Stores department names like 'CSE', 'ECE', 'MECH', 'CIVIL'. "
            "Table students(student_id, name, email, department_id, admission_year): Stores student records. "
            "Join students.department_id = departments.department_id to filter or group students by department."
        ),
    },
    {
        "id": "schema_courses_faculty",
        "text": (
            "Table courses(course_id, course_name, credits, department_id): Stores subjects like 'DBMS', 'OS', 'Data Structures', 'Digital Logic'. "
            "Table faculty(faculty_id, name, email, department_id): Stores professors and their departments. "
            "Join courses.department_id = departments.department_id to find courses offered by a department."
        ),
    },
    {
        "id": "schema_enrollments_marks",
        "text": (
            "Table enrollments(enrollment_id, student_id, course_id, marks, grade): Stores student exam marks (0-100) and letter grades per course. "
            "Join students -> enrollments -> courses on student_id and course_id to answer questions about marks, grades, toppers, or averages."
        ),
    },
    {
        "id": "schema_attendance_rule",
        "text": (
            "Table attendance(attendance_id, student_id, course_id, classes_held, classes_attended): Stores attendance counts per student and course. "
            "Business Rule: Overall attendance percentage for a student is calculated as (SUM(classes_attended) * 100.0 / NULLIF(SUM(classes_held), 0)). "
            "Students with attendance below 75% are considered short on attendance."
        ),
    },
    {
        "id": "example_topper_course",
        "text": (
            "Example Question: Who got the highest marks in DBMS?\n"
            "Verified SQL: SELECT s.name, e.marks FROM students s "
            "JOIN enrollments e ON s.student_id = e.student_id "
            "JOIN courses c ON e.course_id = c.course_id "
            "WHERE c.course_name = 'DBMS' ORDER BY e.marks DESC LIMIT 1;"
        ),
    },
    {
        "id": "example_low_attendance",
        "text": (
            "Example Question: Which students have attendance below 75 percent?\n"
            "Verified SQL: SELECT s.student_id, s.name, "
            "ROUND(SUM(a.classes_attended) * 100.0 / NULLIF(SUM(a.classes_held), 0), 2) AS attendance_pct "
            "FROM students s JOIN attendance a ON s.student_id = a.student_id "
            "GROUP BY s.student_id, s.name "
            "HAVING (SUM(a.classes_attended) * 100.0 / NULLIF(SUM(a.classes_held), 0)) < 75;"
        ),
    },
    {
        "id": "example_dept_average_marks",
        "text": (
            "Example Question: What is the average marks per department?\n"
            "Verified SQL: SELECT d.name AS department, ROUND(AVG(e.marks), 2) AS avg_marks "
            "FROM departments d JOIN students s ON d.department_id = s.department_id "
            "JOIN enrollments e ON s.student_id = e.student_id "
            "GROUP BY d.name ORDER BY avg_marks DESC;"
        ),
    },
    {
        "id": "example_student_total_credits",
        "text": (
            "Example Question: How many total credits is each student enrolled in?\n"
            "Verified SQL: SELECT s.name, COALESCE(SUM(c.credits), 0) AS total_credits "
            "FROM students s LEFT JOIN enrollments e ON s.student_id = e.student_id "
            "LEFT JOIN courses c ON e.course_id = c.course_id "
            "GROUP BY s.student_id, s.name ORDER BY total_credits DESC;"
        ),
    },
]


def ensure_indexed() -> None:
    if collection.count() == 0:
        collection.add(
            ids=[doc["id"] for doc in KNOWLEDGE_DOCS],
            documents=[doc["text"] for doc in KNOWLEDGE_DOCS],
        )


def retrieve_context(question: str, top_k: int = 4) -> list[str]:
    ensure_indexed()
    count = collection.count()
    if count == 0:
        return []
    results = collection.query(query_texts=[question], n_results=min(top_k, count))
    return results["documents"][0] if results and results.get("documents") else []


def add_knowledge(rule_text: str, example_sql: str | None = None) -> dict:
    ensure_indexed()
    doc_id = f"custom_{uuid.uuid4().hex[:8]}"
    full_text = f"Business Rule: {rule_text.strip()}"
    if example_sql and example_sql.strip():
        full_text += f"\nVerified SQL Pattern: {example_sql.strip()}"

    collection.add(ids=[doc_id], documents=[full_text])
    return {
        "id": doc_id,
        "text": full_text,
        "total_rules": collection.count(),
    }
