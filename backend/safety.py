import re

FORBIDDEN_KEYWORDS = (
    r"\b("
    r"INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|"
    r"GRANT|REVOKE|EXEC|EXECUTE|COPY|VACUUM|CALL|DO|SET"
    r")\b"
)


def validate_read_only_sql(sql: str) -> str:
    if not sql or not sql.strip():
        raise ValueError("Empty SQL query generated.")

    cleaned = sql.strip().rstrip(";").strip()

    if ";" in cleaned:
        raise ValueError("Multiple SQL statements are not allowed.")

    if not re.match(r"^(SELECT|WITH)\b", cleaned, flags=re.IGNORECASE):
        raise ValueError("Only read-only SELECT or WITH queries are allowed.")

    match = re.search(FORBIDDEN_KEYWORDS, cleaned, flags=re.IGNORECASE)
    if match:
        raise ValueError(f"Unsafe SQL keyword detected: {match.group(1).upper()}")

    return cleaned
