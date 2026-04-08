import sqlite3

conn = sqlite3.connect("multi_agent.db")
cursor = conn.cursor()

with open("schema.txt", "w", encoding="utf-8") as f:
    tables = cursor.execute('SELECT name, sql FROM sqlite_master WHERE type="table"').fetchall()
    for t in tables:
        f.write(f"[{t[0]}]\n")
        f.write(str(t[1]) + "\n")
        f.write("-" * 40 + "\n")
