import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

SMTP_HOST = 'localhost'
SMTP_HOST_PORT = 1025
subject = 'Welcome to the Placement Portal'
body = 'Thank you for registering on the Placement Portal. We are excited to have you on board!'

def send_email(from_email, to_email, subject, body, html=False):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = to_email

    if html:
        msg.attach(MIMEText(body, "html"))
    else:
        msg.attach(MIMEText(body, "plain"))

    with smtplib.SMTP(SMTP_HOST, SMTP_HOST_PORT) as server:
        server.send_message(msg)