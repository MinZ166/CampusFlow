import json
import sqlite3
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import ai_service # Import our new AI Service module
import notification_service # Import our new notification service

DB_PATH = 'eduguard.db'

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

class RequestHandler(BaseHTTPRequestHandler):
    def _send_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

    def do_OPTIONS(self):
        self.send_response(200, "ok")
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header("Access-Control-Allow-Headers", "X-Requested-With, Content-Type")
        self.end_headers()

    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path == '/api/chat':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            body = json.loads(post_data.decode('utf-8'))
            
            student_id = body.get('student_id', 1) # Default to 1 for demo
            user_message = body.get('message', '')
            
            # Gather comprehensive student data for context injection
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = dict_factory
            cursor = conn.cursor()
            
            try:
                # 1. Profile
                cursor.execute('SELECT * FROM students WHERE id = ?', (student_id,))
                profile = cursor.fetchone()
                
                # 2. Grades
                cursor.execute('''
                    SELECT g.test_name, g.score, g.letter_grade, s.name as subject_name 
                    FROM grades g JOIN subjects s ON g.subject_id = s.id
                    WHERE g.student_id = ?
                ''', (student_id,))
                grades = cursor.fetchall()
                
                # 3. Attendance
                cursor.execute('SELECT date, status, notes FROM attendance WHERE student_id = ?', (student_id,))
                attendance = cursor.fetchall()
                
                # 4. Homework
                cursor.execute('''
                    SELECT h.title, h.due_date, h.status, s.name as subject_name
                    FROM homework h JOIN subjects s ON h.subject_id = s.id
                    WHERE h.student_id = ?
                ''', (student_id,))
                homework = cursor.fetchall()
                
                # 5. Alerts
                cursor.execute('SELECT type, title, message, created_at FROM alerts WHERE student_id = ?', (student_id,))
                alerts = cursor.fetchall()
                
                student_data = {
                    "profile": profile,
                    "grades": grades,
                    "attendance": attendance,
                    "homework": homework,
                    "alerts": alerts
                }
                
                # Call AI Service
                ai_reply = ai_service.generate_chat_response(student_data, user_message)
                
                self._send_response({'response': ai_reply})
            except Exception as e:
                print("Error processing chat:", e)
                self._send_response({'error': 'Failed to process chat'}, 500)
            finally:
                conn.close()
        elif path == '/api/notify':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            body = json.loads(post_data.decode('utf-8'))
            
            to_email = body.get('to_email', notification_service.PARENT_EMAIL)
            subject = body.get('subject', 'EduGuard: Important Update')
            message = body.get('message', 'Please check the EduGuard dashboard for new updates regarding your child.')
            
            result = notification_service.send_email_notification(to_email, subject, message)
            if result['status'] == 'success' or result['status'] == 'simulated':
                self._send_response(result)
            else:
                self._send_response(result, 500)
        else:
            self._send_response({'error': 'Not found'}, 404)

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = dict_factory
        cursor = conn.cursor()

        try:
            if path.startswith('/api/student/') and path.endswith('/stats'):
                student_id = path.split('/')[3]
                
                cursor.execute('SELECT * FROM students WHERE id = ?', (student_id,))
                student = cursor.fetchone()
                
                if not student:
                    self._send_response({'error': 'Not found'}, 404)
                    return

                cursor.execute('SELECT COUNT(*) as total, SUM(CASE WHEN status="Present" THEN 1 ELSE 0 END) as present FROM attendance WHERE student_id = ?', (student_id,))
                att_row = cursor.fetchone()
                total = att_row['total'] or 1
                present = att_row['present'] or 0
                attendance_percent = int((present / total) * 100)

                cursor.execute('SELECT COUNT(*) as count FROM homework WHERE student_id = ? AND status = "Pending"', (student_id,))
                hw_row = cursor.fetchone()
                pending_hw = hw_row['count']

                data = {
                    'profile': student,
                    'stats': {
                        'attendance': attendance_percent,
                        'overallGrade': student['overall_grade'],
                        'pendingHomework': pending_hw
                    }
                }
                self._send_response(data)

            elif path.startswith('/api/student/') and path.endswith('/alerts'):
                student_id = path.split('/')[3]
                
                # Fetch base alerts from DB
                cursor.execute('SELECT * FROM alerts WHERE student_id = ? ORDER BY created_at DESC LIMIT 5', (student_id,))
                db_alerts = cursor.fetchall()
                
                dynamic_alerts = []
                import datetime
                
                # --- AUTOMATED ALERT ENGINE ---
                
                # Rule 1: Attendance below 60%
                cursor.execute('SELECT COUNT(*) as total, SUM(CASE WHEN status="Present" THEN 1 ELSE 0 END) as present FROM attendance WHERE student_id = ?', (student_id,))
                att_row = cursor.fetchone()
                total = att_row['total'] or 1
                present = att_row['present'] or 0
                attendance_percent = int((present / total) * 100)
                
                if attendance_percent < 60:
                    title = "AI Notification: Low Attendance"
                    cursor.execute('SELECT id FROM alerts WHERE student_id = ? AND title = ?', (student_id, title))
                    if not cursor.fetchone():
                        msg = f"Alex's attendance has dropped to {attendance_percent}%. Immediate attention is required."
                        cursor.execute('INSERT INTO alerts (student_id, type, title, message) VALUES (?, ?, ?, ?)', 
                            (student_id, 'urgent', title, msg))
                        conn.commit()
                        notification_service.send_email_notification(notification_service.PARENT_EMAIL, title, msg)
                        
                        dynamic_alerts.append({
                            "id": f"auto_att_{student_id}",
                            "type": "urgent",
                            "title": title,
                            "message": msg,
                            "time": "Just now"
                        })
                
                # Rule 2: Marks drop by 10%
                cursor.execute('SELECT id, name as subject_name FROM subjects')
                subjects = cursor.fetchall()
                for sub in subjects:
                    cursor.execute('''
                        SELECT score, test_name 
                        FROM grades 
                        WHERE student_id = ? AND subject_id = ?
                        ORDER BY date DESC LIMIT 2
                    ''', (student_id, sub['id']))
                    recent_grades = cursor.fetchall()
                    if len(recent_grades) == 2:
                        latest_score = recent_grades[0]['score']
                        prev_score = recent_grades[1]['score']
                        if prev_score - latest_score >= 10:
                            title = f"AI Notification: Grade Drop in {sub['subject_name']}"
                            cursor.execute('SELECT id FROM alerts WHERE student_id = ? AND title = ?', (student_id, title))
                            if not cursor.fetchone():
                                msg = f"Alex's score dropped from {prev_score}% to {latest_score}% in {sub['subject_name']}. Please review this with them."
                                cursor.execute('INSERT INTO alerts (student_id, type, title, message) VALUES (?, ?, ?, ?)', 
                                    (student_id, 'urgent', title, msg))
                                conn.commit()
                                notification_service.send_email_notification(notification_service.PARENT_EMAIL, title, msg)
                                
                                dynamic_alerts.append({
                                    "id": f"auto_grd_{sub['id']}",
                                    "type": "urgent",
                                    "title": title,
                                    "message": msg,
                                    "time": "Just now"
                                })
                
                # Format DB alerts to match frontend expectations if necessary
                formatted_db_alerts = []
                for a in db_alerts:
                    a['time'] = a['created_at'].split(' ')[0] if 'created_at' in a else 'Recently'
                    formatted_db_alerts.append(a)
                
                # Combine dynamic alerts at the top
                combined_alerts = dynamic_alerts + formatted_db_alerts
                
                self._send_response(combined_alerts)

            elif path.startswith('/api/student/') and path.endswith('/details'):
                student_id = path.split('/')[3]
                
                cursor.execute('''
                    SELECT g.test_name, g.score, g.letter_grade, s.name as subject_name 
                    FROM grades g
                    JOIN subjects s ON g.subject_id = s.id
                    WHERE g.student_id = ?
                    ORDER BY g.date DESC
                ''', (student_id,))
                grades = cursor.fetchall()
                
                cursor.execute('SELECT behavior_note FROM students WHERE id = ?', (student_id,))
                student = cursor.fetchone()
                
                data = {
                    'grades': grades,
                    'behavior': student['behavior_note'] if student else ''
                }
                self._send_response(data)
            else:
                self._send_response({'error': 'Not found'}, 404)
        except Exception as e:
            print("Error:", e)
            self._send_response({'error': 'Server error'}, 500)
        finally:
            conn.close()

def run(server_class=HTTPServer, handler_class=RequestHandler, port=3000):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f'Starting Python Backend Server on port {port}...')
    httpd.serve_forever()

if __name__ == '__main__':
    run()
