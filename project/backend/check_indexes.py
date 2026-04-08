import sqlite3

conn = sqlite3.connect("multi_agent.db")
cursor = conn.cursor()

with open("schema_indexes.txt", "w", encoding="utf-8") as f:
    indexes = cursor.execute("SELECT type, name, tbl_name, sql FROM sqlite_master WHERE type='index'").fetchall()
    for idx in indexes:
        f.write(f"[{idx[2]}] {idx[1]}\n")
        f.write(str(idx[3]) + "\n")
        f.write("-" * 40 + "\n")
