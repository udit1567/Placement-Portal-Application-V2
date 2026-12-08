import smtplib
from email import encoders
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

import os

# Defaults target a local MailHog instance; override via env vars in production
# (e.g. Gmail SMTP: smtp.gmail.com / 587 / SMTP_USE_TLS=true + app password).
SMTP_HOST = os.environ.get('SMTP_HOST', 'localhost')
SMTP_HOST_PORT = int(os.environ.get('SMTP_PORT', 1025))
SMTP_USERNAME = os.environ.get('SMTP_USERNAME')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD')
SMTP_USE_TLS = os.environ.get('SMTP_USE_TLS', 'false').lower() == 'true'


def send_email(from_email, to_email, subject, body, html=False, attachment_path=None):

    msg = MIMEMultipart()

    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = to_email

    if html:
        msg.attach(MIMEText(body, "html"))
    else:
        msg.attach(MIMEText(body, "plain"))

    if attachment_path:
        with open(attachment_path, "rb") as f:
            part = MIMEBase("Attachment", f'{attachment_path.split("/")[-1]}')
            part.set_payload(f.read())

        encoders.encode_base64(part)

        part.add_header(
            "Content-Disposition",
            f'attachment; filename="{attachment_path.split("/")[-1]}"')

        msg.attach(part)

    with smtplib.SMTP(SMTP_HOST, SMTP_HOST_PORT) as server:
        if SMTP_USE_TLS:
            server.starttls()
        if SMTP_USERNAME and SMTP_PASSWORD:
            server.login(SMTP_USERNAME, SMTP_PASSWORD)
        server.send_message(msg)