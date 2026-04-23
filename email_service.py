import smtplib
from email.mime.text import MIMEText

SENDER_EMAIL = ""
APP_PASSWORD = ""


def send_email(to_email, name, department, doctor, date, time):

    subject = "Appointment Confirmation"

    body = f"""
Hello {name},

Your appointment has been confirmed.

Department: {department}
Doctor: {doctor}
Date: {date}
Time: {time}

Thank you for using MedSched AI.
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = to_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.send_message(msg)


def send_otp_email(to_email, otp):

    subject = "MedSched AI Email Verification"

    body = f"""
Your OTP for MedSched AI verification is:

{otp}

Do not share this OTP with anyone.
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = to_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.send_message(msg)