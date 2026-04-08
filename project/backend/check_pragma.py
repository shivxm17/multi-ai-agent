import sqlite3

conn = sqlite3.connect("multi_agent.db")
cursor = conn.cursor()

with open("pragma.txt", "w", encoding="utf-8") as f:
    for table in ["tasks", "events", "notes", "users"]:
        f.write(f"--- {table} ---\n")
        info = cursor.execute(f"PRAGMA table_info({table})").fetchall()
        for idx in info:
            f.write(str(idx) + "\n")
