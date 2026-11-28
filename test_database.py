
from database import init_db, get_connection

# Initialize database
init_db()

print("Database initialized successfully!")

# Connect to database
conn = get_connection()

# Get all table names
tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

print("\nTables created:")

for table in tables:
    print(table["name"])

conn.close()

print("\nDatabase testing completed!")
