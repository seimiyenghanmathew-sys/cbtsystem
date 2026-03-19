import sqlite3

def init_db():
    conn = sqlite3.connect("cbt.db")
    cursor = conn.cursor()

    # ===============================
    # Candidates table
    # ===============================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidates(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fullname TEXT NOT NULL,
        age INTEGER NOT NULL,
        email TEXT NOT NULL,
        phone TEXT NOT NULL,
        reg_number TEXT UNIQUE NOT NULL,
        receipt TEXT NOT NULL,
        payment_status TEXT DEFAULT 'Pending',
        login_code TEXT,
        exam_taken INTEGER DEFAULT 0,
        subject1 TEXT,
        subject2 TEXT,
        subject3 TEXT
    )
    """)

    # ===============================
    # Questions table
    # ===============================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS questions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject TEXT NOT NULL,
        question TEXT NOT NULL,
        option_a TEXT NOT NULL,
        option_b TEXT NOT NULL,
        option_c TEXT NOT NULL,
        option_d TEXT NOT NULL,
        correct_answer TEXT NOT NULL
    )
    """)

    # ===============================
    # Answers table
    # ===============================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS answers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL,
        question_id INTEGER NOT NULL,
        selected TEXT,
        FOREIGN KEY(candidate_id) REFERENCES candidates(id),
        FOREIGN KEY(question_id) REFERENCES questions(id)
    )
    """)

    # ===============================
    # Results table
    # ===============================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS results(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL,
        score INTEGER,
        FOREIGN KEY(candidate_id) REFERENCES candidates(id)
    )
    """)

    # ===============================
    # Settings table (optional)
    # ===============================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        whatsapp_number TEXT,
        bank_name TEXT,
        account_name TEXT,
        account_number TEXT,
        exam_price INTEGER,
        exam_duration INTEGER
    )
    """)

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()