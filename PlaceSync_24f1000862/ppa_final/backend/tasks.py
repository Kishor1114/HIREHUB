"""
Celery background tasks.
Run worker : celery -A tasks worker --loglevel=info
Run beat   : celery -A tasks beat   --loglevel=info
"""
from extensions import celery, db
import csv, io, os, smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime, timedelta

SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
SMTP_USER = os.environ.get('SMTP_USER', '')
SMTP_PASS = os.environ.get('SMTP_PASS', '')


def _send_email(to, subject, html_body, attachment=None, att_name=None):
    if not SMTP_USER or not SMTP_PASS:
        print(f'[EMAIL SKIPPED – no SMTP config] To: {to} | Subject: {subject}')
        return
    try:
        msg = MIMEMultipart('alternative')
        msg['From'], msg['To'], msg['Subject'] = SMTP_USER, to, subject
        msg.attach(MIMEText(html_body, 'html'))
        if attachment and att_name:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment)
            encoders.encode_base64(part)
            part.add_header('Content-Disposition', f'attachment; filename="{att_name}"')
            msg.attach(part)
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as s:
            s.starttls()
            s.login(SMTP_USER, SMTP_PASS)
            s.sendmail(SMTP_USER, to, msg.as_string())
    except Exception as exc:
        print(f'[EMAIL ERROR] {exc}')


@celery.task(name='tasks.send_daily_reminders')
def send_daily_reminders():
    from models.database import StudentProfile, PlacementDrive, Application, User
    cutoff = datetime.utcnow() + timedelta(hours=48)
    upcoming = PlacementDrive.query.filter(
        PlacementDrive.status == 'approved',
        PlacementDrive.application_deadline >= datetime.utcnow(),
        PlacementDrive.application_deadline <= cutoff
    ).all()
    students = StudentProfile.query.join(User).filter(User.is_active == True).all()
    sent = 0
    for s in students:
        if not s.user or not s.user.email:
            continue
        applied_ids = {a.drive_id for a in s.applications}
        eligible = [d for d in upcoming if d.id not in applied_ids
                    and (not d.eligibility_cgpa or s.cgpa >= d.eligibility_cgpa)]
        if not eligible:
            continue
        rows = ''.join(
            f'<tr><td>{d.drive_name}</td><td>{d.company.company_name}</td>'
            f'<td>{d.job_title}</td>'
            f'<td>{d.application_deadline.strftime("%d %b %Y %H:%M")}</td></tr>'
            for d in eligible
        )
        body = f"""
        <h2>Placement Portal – Deadline Reminder</h2>
        <p>Hi {s.full_name}, the following drives close within 48 hours:</p>
        <table border="1" cellpadding="6" style="border-collapse:collapse;">
        <tr><th>Drive</th><th>Company</th><th>Role</th><th>Deadline</th></tr>{rows}
        </table>
        <p>Login to the portal to apply.</p>
        """
        _send_email(s.user.email, '⏰ Placement Deadline Reminder', body)
        sent += 1
    return f'Reminders sent to {sent} students'


@celery.task(name='tasks.send_monthly_report')
def send_monthly_report():
    from models.database import PlacementDrive, Application, User
    now   = datetime.utcnow()
    start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    prev  = start.replace(month=now.month - 1) if now.month > 1 else start.replace(year=now.year - 1, month=12)
    drives   = PlacementDrive.query.filter(PlacementDrive.created_at >= prev, PlacementDrive.created_at < start).count()
    apps     = Application.query.filter(Application.application_date >= prev, Application.application_date < start).count()
    selected = Application.query.filter(Application.application_date >= prev, Application.application_date < start, Application.status == 'selected').count()
    month_label = prev.strftime('%B %Y')
    body = f"""
    <html><body style="font-family:Arial,sans-serif;max-width:600px;margin:auto;">
    <h1 style="color:#1a73e8;">Monthly Placement Report – {month_label}</h1><hr/>
    <table width="100%" border="1" cellpadding="10" style="border-collapse:collapse;">
      <tr style="background:#f0f4ff;"><td><b>Drives Conducted</b></td><td>{drives}</td></tr>
      <tr><td><b>Applications Received</b></td><td>{apps}</td></tr>
      <tr style="background:#f0f4ff;"><td><b>Students Selected</b></td><td>{selected}</td></tr>
    </table>
    <p style="color:#555;">Auto-generated on {now.strftime('%d %B %Y')}.</p>
    </body></html>
    """
    admin = User.query.filter_by(role='admin').first()
    if admin:
        _send_email(admin.email, f'Monthly Placement Report – {month_label}', body)
    return f'Monthly report sent for {month_label}'


@celery.task(name='tasks.export_student_csv')
def export_student_csv(student_id, email):
    from models.database import StudentProfile, Application
    student = StudentProfile.query.get(student_id)
    if not student:
        return 'Student not found'
    apps = Application.query.filter_by(student_id=student_id).all()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['Application ID', 'Student ID', 'Student Name',
                'Company Name', 'Drive Title', 'Job Title',
                'Application Date', 'Status', 'Remarks'])
    for a in apps:
        w.writerow([
            a.id, student_id, student.full_name,
            a.drive.company.company_name if a.drive and a.drive.company else '',
            a.drive.drive_name if a.drive else '',
            a.drive.job_title if a.drive else '',
            a.application_date.strftime('%Y-%m-%d'),
            a.status, a.remarks or ''
        ])
    body = f"""
    <h2>Your Placement History Export</h2>
    <p>Hi {student.full_name}, your CSV export is attached ({len(apps)} record(s)).</p>
    """
    _send_email(email, 'Placement History Export',
                body, buf.getvalue().encode(), f'history_{student_id}.csv')
    return f'CSV export done for student {student_id}'
