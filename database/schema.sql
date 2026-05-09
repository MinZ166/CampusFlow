-- Create Database
CREATE DATABASE IF NOT EXISTS eduguard_db;
USE eduguard_db;

-- 1. Students Table
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    grade VARCHAR(20) NOT NULL,
    section VARCHAR(10) NOT NULL,
    school VARCHAR(100) NOT NULL,
    overall_grade VARCHAR(5) DEFAULT 'N/A',
    behavior_note TEXT
);

-- 2. Subjects Table
CREATE TABLE IF NOT EXISTS subjects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL
);

-- 3. Attendance Table
CREATE TABLE IF NOT EXISTS attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    date DATE NOT NULL,
    status ENUM('Present', 'Absent', 'Late') NOT NULL,
    notes TEXT,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

-- 4. Grades Table
CREATE TABLE IF NOT EXISTS grades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    subject_id INT NOT NULL,
    test_name VARCHAR(100) NOT NULL,
    score DECIMAL(5,2) NOT NULL,
    letter_grade VARCHAR(5),
    date DATE NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

-- 5. Homework Table
CREATE TABLE IF NOT EXISTS homework (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    subject_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    due_date DATE NOT NULL,
    status ENUM('Pending', 'Completed', 'Overdue') DEFAULT 'Pending',
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

-- 6. Alerts Table
CREATE TABLE IF NOT EXISTS alerts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    type ENUM('urgent', 'success', 'warning', 'info') DEFAULT 'info',
    title VARCHAR(100) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

-- Insert Initial Mock Data
-- Students
INSERT INTO students (first_name, last_name, grade, section, school, overall_grade, behavior_note)
VALUES ('Alex', 'Johnson', 'Grade 10', 'A', 'Springfield High', 'A-', 'Good, but talkative in Math class.');

-- Subjects
INSERT INTO subjects (name) VALUES ('Math'), ('Science'), ('History'), ('English');

-- Attendance (Mock calculated total in backend based on records)
INSERT INTO attendance (student_id, date, status, notes) VALUES
(1, CURDATE(), 'Absent', 'Missed 1st period (Math).'),
(1, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 'Present', NULL),
(1, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 'Present', NULL);

-- Grades
INSERT INTO grades (student_id, subject_id, test_name, score, letter_grade, date) VALUES
(1, 1, 'Midterm', 88.00, 'B+', DATE_SUB(CURDATE(), INTERVAL 10 DAY)),
(1, 2, 'Science Project', 95.00, 'A', DATE_SUB(CURDATE(), INTERVAL 1 DAY)),
(1, 3, 'Chapter 4 Quiz', 90.00, 'A-', DATE_SUB(CURDATE(), INTERVAL 5 DAY)),
(1, 4, 'Essay 1', 82.00, 'B', DATE_SUB(CURDATE(), INTERVAL 15 DAY));

-- Homework
INSERT INTO homework (student_id, subject_id, title, due_date, status) VALUES
(1, 3, 'History Essay', DATE_ADD(CURDATE(), INTERVAL 1 DAY), 'Pending'),
(1, 1, 'Math Worksheet', DATE_ADD(CURDATE(), INTERVAL 2 DAY), 'Pending'),
(1, 2, 'Lab Report', DATE_SUB(CURDATE(), INTERVAL 1 DAY), 'Completed');

-- Alerts
INSERT INTO alerts (student_id, type, title, message) VALUES
(1, 'urgent', 'Absence Alert', 'Alex was absent for 1st period (Math) today.'),
(1, 'success', 'Grade Update', 'Science project graded: 95/100 (A). Excellent work!'),
(1, 'warning', 'Homework Reminder', 'History essay is due tomorrow.');
