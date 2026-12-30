import sqlite3

DB_FILE = "long_term_memory.db"

# Helper function to run sql command
def run_sql(query, args=()) :
    conn = sqlite3.connect(DB_FILE)
    rows = conn.execute(query, args).fetchall()
    conn.commit() # To make the changes permanent
    conn.close()
    return rows

def init_db():
    query = "CREATE TABLE IF NOT EXISTS " \
        "facts(id INTEGER PRIMARY KEY, fact TEXT UNIQUE)"

    run_sql(query)

def add_fact(fact):
    run_sql(
        "INSERT OR IGNORE INTO facts (fact) VALUES (?)",
        (fact,)
    )
def list_facts():
    return run_sql("SELECT id, fact FROM facts")