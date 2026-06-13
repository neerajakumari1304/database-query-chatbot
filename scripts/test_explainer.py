from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.sql_executor import execute_sql
from src.result_explainer import explain_results

sql = "SELECT id, name, department, salary FROM employees LIMIT 5;"
df, msg = execute_sql(sql)
print("Execution message:", msg)
print(df)
print("\nCalling explainer...")
try:
    explanation = explain_results("Show 5 employees", sql, df)
    print("\nExplanation (repr):\n", repr(explanation))
    try:
        print("Type:", type(explanation), "Length:", len(explanation) if explanation is not None else None)
    except Exception:
        pass
except Exception as e:
    print("Explainer raised:", e)
    if df is not None and not df.empty:
        avg_salary = df['salary'].mean()
        print(f"Fallback: returned {len(df)} rows. Average salary (shown rows): {avg_salary}")

# Direct HF generation (bypass project wrapper) for comparison
try:
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    model_name = "google/flan-t5-small"
    print("\nRunning direct HF generation for comparison (model may be cached)")
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
    system = (
        "You are a helpful assistant that explains SQL query results in concise plain English. "
        "Do not produce SQL or code; provide a short summary and any notable observations."
    )
    preview = df.head(5).to_dict(orient="records") if df is not None and not df.empty else []
    user = (
        f"Original question: Show 5 employees\n"
        f"SQL executed: {sql}\n"
        f"Row count: {len(df) if df is not None else 0}\n"
        f"Preview of results (up to 5 rows): {preview}\n"
        "Provide a short explanation (2-4 sentences)."
    )
    prompt = system + "\n" + user
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True)
    outputs = model.generate(**inputs, max_new_tokens=256)
    direct = tokenizer.decode(outputs[0], skip_special_tokens=True)
    print("\nDirect HF Explanation (repr):\n", repr(direct))
    print("Direct HF Explanation:\n", direct)
except Exception as e:
    print("Direct HF generation failed:", e)
