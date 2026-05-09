import sqlite3
import os

DB_PATH = 'eduguard.db'

def setup_db():
    # Remove existing db if any for a clean start
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create Tables
    cursor.execute('''
        CREATE TABLE students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            grade TEXT NOT NULL,
            section TEXT NOT NULL,
            school TEXT NOT NULL,
            overall_grade TEXT DEFAULT 'N/A',
            behavior_note TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL,
            notes TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            test_name TEXT NOT NULL,
            score REAL NOT NULL,
            letter_grade TEXT,
            date TEXT NOT NULL,
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(subject_id) REFERENCES subjects(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE homework (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(subject_id) REFERENCES subjects(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            type TEXT DEFAULT 'info',
            title TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    ''')

    # Insert Data
    cursor.execute('''
        INSERT INTO students (first_name, last_name, grade, section, school, overall_grade, behavior_note)
        VALUES ('Alex', 'Johnson', 'Grade 10', 'A', 'Springfield High', 'A-', 'Good, but talkative in Math class.')
    ''')

    subjects = [('Math',), ('Science',), ('History',), ('English',)]
    cursor.executemany('INSERT INTO subjects (name) VALUES (?)', subjects)

    attendance = [
        (1, '2023-10-25', 'Absent', 'Missed 1st period (Math).'),
        (1, '2023-10-24', 'Present', None),
        (1, '2023-10-23', 'Present', None)
    ]
    cursor.executemany('INSERT INTO attendance (student_id, date, status, notes) VALUES (?, ?, ?, ?)', attendance)

    grades = [
        (1, 1, 'Midterm', 88.00, 'B+', '2023-10-15'),
        (1, 2, 'Science Project', 95.00, 'A', '2023-10-24'),
        (1, 3, 'Chapter 4 Quiz', 90.00, 'A-', '2023-10-20'),
        (1, 4, 'Essay 1', 82.00, 'B', '2023-10-10')
    ]
    cursor.executemany('INSERT INTO grades (student_id, subject_id, test_name, score, letter_grade, date) VALUES (?, ?, ?, ?, ?, ?)', grades)

    homework = [
        (1, 3, 'History Essay', '2023-10-26', 'Pending'),
        (1, 1, 'Math Worksheet', '2023-10-27', 'Pending'),
        (1, 2, 'Lab Report', '2023-10-24', 'Completed')
    ]
    cursor.executemany('INSERT INTO homework (student_id, subject_id, title, due_date, status) VALUES (?, ?, ?, ?, ?)', homework)

    alerts = [
        (1, 'urgent', 'Absence Alert', 'Alex was absent for 1st period (Math) today.'),
        (1, 'success', 'Grade Update', 'Science project graded: 95/100 (A). Excellent work!'),
        (1, 'warning', 'Homework Reminder', 'History essay is due tomorrow.')
    ]
    cursor.executemany('INSERT INTO alerts (student_id, type, title, message) VALUES (?, ?, ?, ?)', alerts)

    conn.commit()
    conn.close()
    print(f"Database created and populated successfully at {DB_PATH}")

if __name__ == '__main__':
    setup_db()
