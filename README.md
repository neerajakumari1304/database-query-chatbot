# AI-Powered SQL Chatbot

Project that uses Streamlit, LangChain (OpenAI/Google Gemini), and PostgreSQL to convert natural language questions into SQL, run safe queries, and explain results.

## Overview

This project demonstrates a simple AI-powered SQL chatbot that:

- Accepts a natural language question.
- Generates a SQL `SELECT` query using an LLM.
- Validates the SQL for syntax and safety.
- Executes safe queries on a PostgreSQL `employees` table.
- Displays results and an LLM-generated explanation.

## Architecture

- `app.py` — Streamlit UI.
- `src/sql_generator.py` — LLM-driven SQL generation.
- `src/sql_validator.py` — SQL parsing and safety checks.
- `src/sql_executor.py` — Execute queries and return pandas DataFrame.
- `src/result_explainer.py` — Summarize and explain results via LLM.
- `database/create_db.py` — Creates and seeds the PostgreSQL `employees` table.

## Installation

1. Clone repository (or place files in a directory).
2. Create a Python virtual environment and activate it.

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

3. Create a `.env` file (see `.env.example`) and set your PostgreSQL credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=sql_chatbot_db
DB_USER=chatbot_db
DB_PASSWORD=your_password
DB_SCHEMA=chatbot_db
```

Optionally set `OPENAI_API_KEY` or `GOOGLE_API_KEY` and `PROVIDER` (OPENAI or GOOGLE).

4. Create the database:

```bash
python database/create_db.py
```

## Running

```bash
streamlit run app.py
```

## Example Questions

- "List all employees in the Sales department."
- "Show average salary by department."
- "Who are the top 3 highest paid employees?"

## Notes

- The generator is prompted to return SQL only. The validator blocks non-SELECT and dangerous statements.
- API keys must be provided via `.env`.

## Local Hugging Face (free) fallback

- If `OPENAI_API_KEY` is not set, the project prefers a local Hugging Face model (`google/flan-t5-small`).
- The first run will download model weights; subsequent runs will use the cached files.
- To force usage of OpenAI instead, set `OPENAI_API_KEY` in your `.env`.

### Quick commands (Windows `cmd`)

```cmd
pip install -r requirements.txt
python database/create_db.py
streamlit run app.py --server.port 8501
```

Open `http://localhost:8501` in your browser.
