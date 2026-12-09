import { useEffect, useState } from "react";

const API_BASE = "http://127.0.0.1:8000";

const SAMPLE_QUESTIONS = [
  "Which students are short on attendance?",
  "Who got the highest marks in DBMS?",
  "What is the average marks per department?",
  "How many total credits is each student enrolled in?",
];

export default function App() {
  const [question, setQuestion] = useState(SAMPLE_QUESTIONS[0]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [data, setData] = useState(null);
  const [health, setHealth] = useState(null);
  const [showRag, setShowRag] = useState(true);

  useEffect(() => {
    fetch(`${API_BASE}/health`)
      .then((res) => res.json())
      .then((info) => setHealth(info))
      .catch(() => setHealth(null));
  }, []);

  async function handleAsk(e, overrideQuestion) {
    if (e) e.preventDefault();
    const q = (overrideQuestion ?? question).trim();
    if (!q) return;

    setQuestion(q);
    setLoading(true);
    setError("");

    try {
      const res = await fetch(`${API_BASE}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q }),
      });
      const json = await res.json();
      if (!res.ok) {
        throw new Error(json.detail || "Request failed");
      }
      setData(json);
    } catch (err) {
      setError(
        err.message === "Failed to fetch"
          ? "Cannot reach FastAPI backend at http://127.0.0.1:8000. Make sure Uvicorn is running."
          : err.message
      );
      setData(null);
    } finally {
      setLoading(false);
    }
  }

  const columns = data?.results?.length ? Object.keys(data.results[0]) : [];

  return (
    <div className="container">
      <header className="header">
        <div>
          <h1>Text-to-SQL RAG Explorer</h1>
          <p>Ask plain-English questions about student_db powered by ChromaDB + Gemini</p>
        </div>
        <div className={`status-badge ${health ? "status-online" : "status-offline"}`}>
          {health ? `API Online • ${health.students_in_db} Students` : "API Offline"}
        </div>
      </header>

      <div className="card">
        <form className="search-form" onSubmit={handleAsk}>
          <input
            className="search-input"
            type="text"
            placeholder="Ask a question about students, marks, courses, or attendance..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
          />
          <button className="ask-btn" type="submit" disabled={loading}>
            {loading ? "Thinking..." : "Ask Database"}
          </button>
        </form>

        <div className="samples">
          {SAMPLE_QUESTIONS.map((sample) => (
            <button
              key={sample}
              type="button"
              className="sample-pill"
              onClick={() => handleAsk(null, sample)}
            >
              {sample}
            </button>
          ))}
        </div>
      </div>

      {error && <div className="error-box">{error}</div>}

      {data && (
        <>
          {data.answer && (
            <div className="card answer-card">
              <div className="section-header">
                <h2>AI Answer</h2>
              </div>
              <p className="answer-text">{data.answer}</p>
            </div>
          )}

          <div className="card">
            <div className="section-header">
              <h2>Query Results</h2>
              <span className="count-tag">{data.row_count} rows</span>
            </div>

            {data.results.length === 0 ? (
              <p>No matching rows found.</p>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      {columns.map((col) => (
                        <th key={col}>{col}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {data.results.map((row, idx) => (
                      <tr key={idx}>
                        {columns.map((col) => (
                          <td key={col}>{String(row[col] ?? "")}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          <div className="card">
            <div className="section-header">
              <h2>Generated PostgreSQL Query</h2>
            </div>
            <pre className="sql-box">{data.sql}</pre>
          </div>

          <div className="card">
            <div className="section-header">
              <h2>Retrieved ChromaDB RAG Context ({data.retrieved_context?.length || 0})</h2>
              <button
                type="button"
                className="sample-pill"
                onClick={() => setShowRag((prev) => !prev)}
              >
                {showRag ? "Hide" : "Show"}
              </button>
            </div>
            {showRag && (
              <ul className="rag-list">
                {data.retrieved_context?.map((chunk, idx) => (
                  <li key={idx} className="rag-item">
                    {chunk}
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </div>
  );
}
