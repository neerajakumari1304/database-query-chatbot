"""
sql_generator.py
Responsible for converting a natural language question into a SQL query using an LLM.
"""
from typing import Optional
import re
import os
from dotenv import load_dotenv

load_dotenv()

PROVIDER = os.getenv("PROVIDER", "OPENAI").upper()


def _clean_sql(text: str) -> str:
    # Remove markdown fences and trailing commentary
    text = re.sub(r"```sql|```|`", "", text, flags=re.IGNORECASE)
    # Extract first SELECT statement
    m = re.search(r"(SELECT[\s\S]*?;)", text, flags=re.IGNORECASE)
    if m:
        return m.group(1).strip()
    # Fallback: return whole text
    return text.strip()


def get_llm():
    """Return a LangChain chat model based on PROVIDER env var.

    Tries OpenAI then Google Gemini if configured.
    """
    # Prefer local HF fallback when no OPENAI_API_KEY is present so the app works offline.
    if PROVIDER == "GOOGLE":
        from langchain.chat_models import ChatGoogleGemini

        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY is not set in environment")
        return ChatGoogleGemini()  # relies on env var or gcloud configuration

    # If an OpenAI API key is present, try LangChain/OpenAI first.
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        try:
            from langchain.chat_models import ChatOpenAI

            return ChatOpenAI(temperature=0)
        except Exception:
            # Fallback to OpenAI SDK if LangChain wrapper is unavailable
            try:
                import openai

                class _OpenAIFallback:
                    def __init__(self, model_name: str = "gpt-3.5-turbo"):
                        self.model = model_name

                    def predict(self, prompt: str) -> str:
                        resp = openai.ChatCompletion.create(
                            model=self.model,
                            messages=[{"role": "user", "content": prompt}],
                            temperature=0,
                        )
                        return resp["choices"][0]["message"]["content"]

                return _OpenAIFallback()
            except Exception:
                pass

    # If no OpenAI key (or previous fallbacks failed), prefer local HF model.
    try:
        from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

        class _HFFallback:
            def __init__(self, model_name: str = "google/flan-t5-small"):
                self.model_name = model_name
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

            def predict(self, prompt: str) -> str:
                inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True)
                outputs = self.model.generate(**inputs, max_new_tokens=256)
                return self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        return _HFFallback()
    except Exception:
        # As a last resort, try OpenAI SDK even if key missing (it may be set globally), then raise.
        try:
            import openai

            class _OpenAIFallback2:
                def __init__(self, model_name: str = "gpt-3.5-turbo"):
                    self.model = model_name

                def predict(self, prompt: str) -> str:
                    resp = openai.ChatCompletion.create(
                        model=self.model,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0,
                    )
                    return resp["choices"][0]["message"]["content"]

            return _OpenAIFallback2()
        except Exception:
            raise RuntimeError("No usable LLM backend found (LangChain/OpenAI/Transformers)")


def generate_sql(prompt_question: str, table_schema: Optional[str] = None) -> str:
    """
    Generate a SQL SELECT query from a natural language question.

    Args:
        prompt_question: Natural language question.
        table_schema: Optional schema description to include in prompt.

    Returns:
        SQL query string (ideally a single SELECT statement ending with a semicolon).
    """
    schema_text = table_schema or (
        "Table: employees(id INTEGER PRIMARY KEY, name TEXT, department TEXT, salary INTEGER)"
    )
    question_l = prompt_question.strip().lower()

    if re.search(r"\b(show|list|get|display)\b.*\b(all\s+)?employees\b", question_l):
        return "SELECT * FROM employees;"

    llm = get_llm()

    system = (
        "You are an assistant that converts natural language questions into a single valid SQL SELECT query. "
        "Return ONLY the SQL query, nothing else. Always produce a single SELECT statement ending with a semicolon. "
        "Do not include explanation or markdown formatting."
    )

    user = f"Schema: {schema_text}\nQuestion: {prompt_question}\nSQL:" 

    # Use simple chat predict/run depending on LLM
    prompt = system + "\n" + user
    try:
        # Try LangChain/LLM predict-style API
        response = llm.predict(prompt)
    except Exception:
        try:
            # Some LLM wrappers expose a `__call__` or `generate` API
            if callable(llm):
                response = llm(prompt)
            else:
                response = str(llm)
        except Exception as e:
            raise RuntimeError(f"LLM generation failed: {e}")

    sql = _clean_sql(response)
    sql = re.sub(
        r"^\s*SELECT\s+employees\s+FROM\s+employees\s*;?\s*$",
        "SELECT * FROM employees;",
        sql,
        flags=re.IGNORECASE,
    )

    # Heuristic: if user asked for "top"/"highest"/"lowest" results but the LLM
    # didn't include an ORDER BY, append an ORDER BY on `salary` and a LIMIT.
    try:
        pq = prompt_question.lower()
        sql_l = sql.lower()
        if ("top" in pq or "highest" in pq or "largest" in pq or "max" in pq or "lowest" in pq or "smallest" in pq or "least" in pq) and "order by" not in sql_l:
            # parse an integer from the question, default to 5
            m = re.search(r"(\d+)", prompt_question)
            n = int(m.group(1)) if m else 5
            # decide asc/desc
            asc = any(k in pq for k in ("lowest", "smallest", "least"))
            # only add ORDER BY salary if salary referenced in SQL or schema
            schema_l = (table_schema or schema_text).lower() if 'schema_text' in locals() or table_schema else (table_schema or "")
            if "salary" in sql_l or "salary" in schema_l:
                sql = sql.rstrip(";") + (f" ORDER BY salary {'ASC' if asc else 'DESC'} LIMIT {n};")
    except Exception:
        # don't fail generation for heuristic errors
        pass
    return sql
