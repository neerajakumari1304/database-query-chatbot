"""
Streamlit app to interact with the AI-powered SQL chatbot.
"""
import streamlit as st
from dotenv import load_dotenv
import os
from src.sql_generator import generate_sql
from src.sql_validator import validate_sql
from src.sql_executor import execute_sql
from src.result_explainer import explain_results
from src.db_config import get_database_label, get_database_url

load_dotenv()

st.set_page_config(page_title="AI SQL Chatbot", layout="wide")

st.title("AI-Powered SQL Chatbot")

st.write(
    "Ask a question about the sample `employees` database. The model will generate a SELECT query, which will be validated and executed if safe."
)

db_path = os.getenv("DATABASE_PATH", "database/sample.db")
database_url = get_database_url()
table_schema = os.getenv(
    "TABLE_SCHEMA",
    "Table: employees(id INTEGER PRIMARY KEY, name TEXT, department TEXT, salary INTEGER)",
)

if database_url:
    st.info(f"Using PostgreSQL database: {get_database_label()}.")

question = st.text_input("Enter your question:")
col1, col2 = st.columns([3, 1])

with col2:
    run = st.button("Run")

if run and question:
    st.subheader("Generated SQL")
    try:
        sql = generate_sql(question, table_schema=table_schema)
        st.code(sql)
    except Exception as e:
        st.error(f"SQL generation failed: {e}")
        st.stop()

    st.subheader("Validation")
    valid, msg = validate_sql(sql)
    if not valid:
        st.error(f"Validation failed: {msg}")
    else:
        st.success("Validation passed — executing query")

        df, exec_msg = execute_sql(sql, db_path=db_path)
        if exec_msg != "OK":
            st.error(exec_msg)
        else:
            st.subheader("Results")
            if df.empty:
                st.info("Query executed but returned no rows.")
            else:
                st.dataframe(df)

            st.subheader("Explanation")
            try:
                explanation = explain_results(question, sql, df)
                st.write(explanation)
            except Exception as e:
                st.error(f"Explanation generation failed: {e}")

elif run and not question:
    st.warning("Please enter a question before running.")
