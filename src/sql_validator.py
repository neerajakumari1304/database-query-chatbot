"""
sql_validator.py
Validates SQL for syntax and safety. Allows only single SELECT statements.
"""
from typing import Tuple
import sqlparse
import re


FORBIDDEN = ["DROP", "DELETE", "TRUNCATE", "ALTER", "UPDATE", "INSERT", "REPLACE", "GRANT", "REVOKE"]


def validate_sql(sql: str) -> Tuple[bool, str]:
    """
    Validate SQL string. Returns (is_valid, message).

    Checks:
    - Parses SQL using sqlparse.
    - Blocks queries containing forbidden keywords.
    - Allows only SELECT statements (single statement).
    """
    if not sql or not sql.strip():
        return False, "Empty SQL"

    # Basic forbidden check
    up = sql.upper()
    for kw in FORBIDDEN:
        if re.search(r"\b" + re.escape(kw) + r"\b", up):
            return False, f"Forbidden keyword detected: {kw}"

    # Split statements
    statements = sqlparse.split(sql)
    if len(statements) > 1:
        return False, "Multiple statements detected — only single SELECT allowed"

    parsed = sqlparse.parse(sql)
    if not parsed:
        return False, "Invalid SQL syntax"

    stmt = parsed[0]
    # Get first meaningful token
    for token in stmt.tokens:
        if not token.is_whitespace:
            tval = token.value.upper()
            if tval.startswith("SELECT"):
                return True, "OK"
            else:
                return False, "Only SELECT statements are allowed"

    return False, "Could not validate SQL"
