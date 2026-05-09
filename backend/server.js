const express = require('express');
const cors = require('cors');
const db = require('./db');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());

// --- API Endpoints ---

// Get basic student info & stats
app.get('/api/student/:id/stats', async (req, res) => {
    try {
        const studentId = req.params.id;
        
        // Fetch student profile
        const [studentRows] = await db.query('SELECT * FROM students WHERE id = ?', [studentId]);
        if (studentRows.length === 0) return res.status(404).json({ error: 'Student not found' });
        const student = studentRows[0];

        // Fetch attendance %
        const [attendanceRows] = await db.query('SELECT COUNT(*) as total, SUM(CASE WHEN status="Present" THEN 1 ELSE 0 END) as present FROM attendance WHERE student_id = ?', [studentId]);
        const totalDays = attendanceRows[0].total || 1;
        const presentDays = attendanceRows[0].present || 0;
        const attendancePercent = Math.round((presentDays / totalDays) * 100);

        // Fetch pending homework count
        const [hwRows] = await db.query('SELECT COUNT(*) as pendingCount FROM homework WHERE student_id = ? AND status = "Pending"', [studentId]);
        
        res.json({
            profile: student,
            stats: {
                attendance: attendancePercent,
                overallGrade: student.overall_grade,
                pendingHomework: hwRows[0].pendingCount
            }
        });
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: 'Database error' });
    }
});

// Get alerts for a student
app.get('/api/student/:id/alerts', async (req, res) => {
    try {
        const studentId = req.params.id;
        const [alerts] = await db.query('SELECT * FROM alerts WHERE student_id = ? ORDER BY created_at DESC LIMIT 5', [studentId]);
        res.json(alerts);
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: 'Database error' });
    }
});

// Get detailed records (for chatbot)
app.get('/api/student/:id/details', async (req, res) => {
    try {
        const studentId = req.params.id;
        
        // Fetch grades with subject names
        const [grades] = await db.query(`
            SELECT g.test_name, g.score, g.letter_grade, s.name as subject_name 
            FROM grades g
            JOIN subjects s ON g.subject_id = s.id
            WHERE g.student_id = ?
            ORDER BY g.date DESC
        `, [studentId]);

        // Fetch behavior note
        const [studentRows] = await db.query('SELECT behavior_note FROM students WHERE id = ?', [studentId]);

        res.json({
            grades,
            behavior: studentRows[0].behavior_note
        });
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: 'Database error' });
    }
});

app.listen(PORT, () => {
    console.log(`EduGuard Backend Server running on port ${PORT}`);
});
