import sqlite3

conn = sqlite3.connect('eduguard.db')
cursor = conn.cursor()

tables = ['students', 'subjects', 'attendance', 'grades', 'homework', 'alerts']

with open('../database_view.md', 'w') as f:
    f.write("# Database Snapshot (`eduguard.db`)\n\n")
    
    for table in tables:
        f.write(f"## Table: `{table}`\n\n")
        
        cursor.execute(f"PRAGMA table_info({table})")
        columns = [info[1] for info in cursor.fetchall()]
        
        f.write("| " + " | ".join(columns) + " |\n")
        f.write("|" + "|".join(["---" for _ in columns]) + "|\n")
        
        cursor.execute(f"SELECT * FROM {table}")
        rows = cursor.fetchall()
        for row in rows:
            # Convert None to 'NULL' and escape pipe characters
            safe_row = [str(val).replace('|', '\\|') if val is not None else 'NULL' for val in row]
            f.write("| " + " | ".join(safe_row) + " |\n")
        f.write("\n")

conn.close()
print("Database dumped to database_view.md")
