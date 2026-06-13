"""
Run a test SELECT query through the project's validator and executor.
Attempts to call the explainer but falls back if LLM keys are not set.
"""
import sys
from pathlib import Path
# Ensure project root is on sys.path so `src` package can be imported
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.sql_validator import validate_sql
from src.sql_executor import execute_sql
from src.result_explainer import explain_results
import os
import pandas as pd


def main():
    # Use a safe test query
    sql = "SELECT id, name, department, salary FROM employees LIMIT 5;"
    print("SQL:\n", sql)

    valid, msg = validate_sql(sql)
    print("Validation:", valid, msg)
    if not valid:
        return

    df, exec_msg = execute_sql(sql)
    if exec_msg != "OK":
        print("Execution error:", exec_msg)
        return

    print("Results:\n", df)

    # Try explanation via LLM, but handle missing API keys
    try:
        explanation = explain_results("Show 5 employees", sql, df)
        print("\nExplanation:\n", explanation)
    except Exception as e:
        print("\nExplanation unavailable (LLM error):", e)
        # Provide a simple fallback explanation
        if isinstance(df, pd.DataFrame) and not df.empty:
            avg_salary = df['salary'].mean()
            print(f"Fallback: returned {len(df)} rows. Average salary (shown rows): {avg_salary}")


if __name__ == '__main__':
    main()
