import sqlite3
from datetime import datetime, timedelta

def insert_mock_data():
    db_path = 'eduguard.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    student_id = 1
    
    # 1. Trigger Grade Drop Alert
    # We will insert a new grade for Math (subject_id = 1).
    # Previous score was 88 (or whatever is in DB), we will insert 65.
    
    today = datetime.now().strftime('%Y-%m-%d')
    cursor.execute('''
        INSERT INTO grades (student_id, subject_id, test_name, score, letter_grade, date)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (student_id, 1, 'Pop Quiz', 65.0, 'D', today))
    
    print("Inserted mock grade: 65% for Math (Subject 1) on", today)
    
    # 2. Trigger Attendance Drop Alert
    # Insert multiple absent records to drop attendance below 60%
    # Assuming there are currently 3 records, we need 3 absent records to drop it to 33% or 50%
    
    for i in range(1, 4):
        absent_date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        cursor.execute('''
            INSERT INTO attendance (student_id, date, status, notes)
            VALUES (?, ?, ?, ?)
        ''', (student_id, absent_date, 'Absent', 'Simulated absence for testing.'))
        
    print("Inserted 3 mock 'Absent' records.")
    
    conn.commit()
    conn.close()
    
    print("\nSuccess! Mock data inserted.")
    print("Go to http://localhost:8080/index.html and refresh the dashboard to see the automated emails trigger.")

if __name__ == '__main__':
    insert_mock_data()
