import sqlite3

def init_db():
    # 1. Connect to the database (it will create 'campus.db' if it doesn't exist)
    connection = sqlite3.connect("campus.db")
    cursor = connection.cursor()

    # 2. Write the SQL command to create our table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            subject TEXT NOT NULL,
            semester INTEGER NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 3. Save changes and close
    connection.commit()
    connection.close()
    print("Database and 'documents' table initialized successfully!")

if __name__ == "__main__":
    init_db()