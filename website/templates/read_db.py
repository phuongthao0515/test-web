import sqlite3

# Connect to the database
conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# Execute a query
cursor.execute("SELECT * FROM my_table")

# Fetch results
rows = cursor.fetchall()
for row in rows:
    print(row)

conn.close()
