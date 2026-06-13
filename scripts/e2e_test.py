from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.sql_generator import generate_sql
from src.sql_validator import validate_sql
from src.sql_executor import execute_sql
from src.result_explainer import explain_results

question = "Show the top 5 highest paid employees"
print("Question:", question)

# Generate SQL
try:
    sql = generate_sql(question)
    print("Generated SQL:\n", sql)
except Exception as e:
    print("SQL generation failed:", e)
    raise SystemExit(1)

# Validate
valid, msg = validate_sql(sql)
print("Validation:", valid, msg)
if not valid:
    raise SystemExit(1)

# Execute
df, exec_msg = execute_sql(sql)
print("Execution message:", exec_msg)
print(df)
if exec_msg != "OK":
    raise SystemExit(1)

# Explain
try:
    explanation = explain_results(question, sql, df)
    print("\nExplanation:\n", explanation)
except Exception as e:
    print("Explainer failed:", e)
    raise SystemExit(1)
