from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.sql_executor import execute_sql

sql = "SELECT id, name, department, salary FROM employees LIMIT 5;"
df, msg = execute_sql(sql)
print("Execution message:", msg)
print(df)

# Direct HF generation using same prompt as explain_results
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
model_name = "google/flan-t5-small"
print("\nLoading model for direct explain (may be cached):", model_name)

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
print("\nDirect HF Explanation:\n", direct)
