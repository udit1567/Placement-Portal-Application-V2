import smtplib
from email import encoders
from email.mime.base import MIMEBase
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

SMTP_HOST = 'localhost'
SMTP_HOST_PORT = 1025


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
        server.send_message(msg)