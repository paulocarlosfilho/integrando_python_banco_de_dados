import sqlite3

conn = sqlite3.connect('sqlalchemy_example.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print("Tabelas no banco de dados:")
for table in tables:
    print(table[0])

conn.close()