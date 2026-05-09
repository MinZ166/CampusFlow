import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

# For demonstration, configure these in .env
SMTP_SERVER = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
SMTP_USER = os.environ.get('SMTP_USER', '')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
PARENT_EMAIL = os.environ.get('PARENT_EMAIL', 'parent@example.com')

def send_email_notification(to_email, subject, body):
    """
    Sends an email using the configured SMTP server.
    """
    if not SMTP_USER or not SMTP_PASSWORD:
        print("SMTP_USER or SMTP_PASSWORD not set. Simulating email send.")
        print(f"--- EMAIL SIMULATION ---")
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        print(f"Body: {body}")
        print(f"------------------------")
        return {"status": "simulated", "message": "SMTP credentials not provided. Check server logs for simulated email."}

    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_USER
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        text = msg.as_string()
        server.sendmail(SMTP_USER, to_email, text)
        server.quit()
        
        print(f"Email successfully sent to {to_email}")
        return {"status": "success", "message": "Email sent successfully"}
    except Exception as e:
        print(f"Failed to send email: {e}")
        return {"status": "error", "message": str(e)}

if __name__ == '__main__':
    # Test function
    send_email_notification('test@example.com', 'Test Subject', 'This is a test email body.')
