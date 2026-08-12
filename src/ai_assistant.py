"""
ai_assistant.py
Phase 21 - AI Assistant (Natural Language -> SQL)

Lets a user type a plain-English question about measles immunization
coverage, converts it to SQL using Groq's LLM, executes it safely
against PostgreSQL, and returns a plain-English answer.
"""

import os
import psycopg2
from dotenv import load_dotenv
from groq import Groq

# Load GROQ_API_KEY from .env into the environment
load_dotenv()

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


SCHEMA_DESCRIPTION = """
Table: clean_measles_data
Columns:
  - id (integer)
  - country_code (text, 3-letter ISO code, e.g. 'RWA', 'USA')
  - year (integer, 2000-2025)
  - coverage_percent (numeric, measles immunization coverage among 1-year-olds, 0-100)

Table: region_lookup
Columns:
  - country_code (text, 3-letter ISO code)
  - who_region (text, one of: AFRO, AMRO, EMRO, EURO, SEARO, WPRO)
"""

SYSTEM_PROMPT = f"""You are a SQL generator for a PostgreSQL database about WHO measles immunization coverage.

Database schema:
{SCHEMA_DESCRIPTION}

Rules:
- Only generate SELECT statements. Never generate INSERT, UPDATE, DELETE, DROP, ALTER, or any other statement that modifies data.
- Only use the exact table and column names listed above.
- Return ONLY the raw SQL query. No explanation, no markdown formatting, no code fences, no semicolon-separated multiple statements.
- If the question cannot be answered using this schema, respond with exactly: CANNOT_ANSWER
"""


def generate_sql(question):
    """
    Send the user's English question to Groq, along with the schema
    and rules, and get back a SQL query (or CANNOT_ANSWER).
    """
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question}
        ],
        temperature=0
    )

    sql = response.choices[0].message.content.strip()
    return sql


def is_safe_select(sql):
    """
    Return True only if the SQL is a single, safe SELECT statement.
    Rejects anything that could modify data, even if the LLM
    was told not to generate it - this is a second, independent
    layer of defense, not just a rules reminder.
    """
    normalized = sql.strip().lower()

    if not normalized.startswith("select"):
        return False

    forbidden = ["insert", "update", "delete", "drop", "alter", "truncate", "create", ";"]
    for word in forbidden:
        if word in normalized:
            return False

    return True


def run_query(sql):
    """
    Execute a validated SELECT query against PostgreSQL and
    return the results as a list of rows, plus column names.
    """
    conn = psycopg2.connect(
        dbname="who_immunization",
        user="postgres",
        password=os.environ.get("POSTGRES_PASSWORD")
    )
    cursor = conn.cursor()
    cursor.execute(sql)

    columns = [desc[0] for desc in cursor.description]
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return columns, rows


def ask(question):
    """
    Full pipeline: question -> SQL -> validate -> execute -> display.
    """
    sql = generate_sql(question)

    if sql == "CANNOT_ANSWER":
        print("Sorry, I can't answer that using the available data.")
        return

    if not is_safe_select(sql):
        print("Generated query failed safety validation. Refusing to run it.")
        print(f"(Rejected SQL: {sql})")
        return

    print(f"\nGenerated SQL:\n{sql}\n")

    try:
        columns, rows = run_query(sql)
    except Exception as e:
        print(f"Error running query: {e}")
        return

    print(f"Results ({len(rows)} row(s)):")
    print(" | ".join(columns))
    for row in rows[:20]:
        print(" | ".join(str(v) for v in row))

    if len(rows) > 20:
        print(f"... and {len(rows) - 20} more rows")


def main():
    print("Measles Immunization AI Assistant")
    print("Ask a question about WHO measles coverage data (or type 'quit' to exit)\n")

    while True:
        question = input("Your question: ").strip()
        if question.lower() in ("quit", "exit"):
            break
        if not question:
            continue
        ask(question)
        print()


if __name__ == "__main__":
    main()