"""
result_explainer.py
Generate a plain-English explanation of query results using an LLM.
"""
from typing import Optional
import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

def get_llm_for_explainer():
    from src.sql_generator import get_llm

    return get_llm()


def explain_results(question: str, sql: str, df: Optional[pd.DataFrame]) -> str:
    """
    Use an LLM to explain the results concisely.
    """
    llm = get_llm_for_explainer()

    rows = len(df) if df is not None else 0
    preview = df.head(5).to_dict(orient="records") if df is not None and not df.empty else []

    system = (
        "You are a helpful assistant that explains SQL query results in concise plain English. "
        "Do not produce SQL or code; provide a short summary and any notable observations."
    )

    user = (
        f"Original question: {question}\n"
        f"SQL executed: {sql}\n"
        f"Row count: {rows}\n"
        f"Preview of results (up to 5 rows): {preview}\n"
        "Provide a short explanation (2-4 sentences)."
    )

    prompt = system + "\n" + user
    try:
        resp = llm.predict(prompt)
    except Exception:
        try:
            # Fallback to OpenAI ChatCompletion if LangChain model isn't working
            import openai

            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                # If no OpenAI key, fall back to HuggingFace local model
                from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

                model_name = "google/flan-t5-small"
                tokenizer = AutoTokenizer.from_pretrained(model_name)
                model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
                inputs = tokenizer(system + "\n" + user, return_tensors="pt", truncation=True)
                outputs = model.generate(**inputs, max_new_tokens=256)
                resp = tokenizer.decode(outputs[0], skip_special_tokens=True)
            else:
                openai.api_key = api_key
                chat = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
                    temperature=0.2,
                )
                resp = chat["choices"][0]["message"]["content"]
        except Exception as e:
            return f"Explainer LLM error: {e}"

    return resp.strip()
