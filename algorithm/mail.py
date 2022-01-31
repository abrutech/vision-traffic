import smtplib, ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_email(EMAIL_ID, PASSWORD, to, subject, body):
    context = ssl.create_default_context()

    try:
        with smtplib.SMTP_SSL(host="mail.privateemail.com", port=465, context=context) as email_server:
            email_server.login(EMAIL_ID, PASSWORD)

            message = MIMEMultipart()
            message["From"] = EMAIL_ID
            message["To"] = ', '.join(to)
            message["Subject"] = subject
            message.attach(MIMEText(body))

            email_server.sendmail(EMAIL_ID, to, message.as_string())
    
    except smtplib.SMTPAuthenticationError as e:
        print("Authentication error")
        print("Enable captcha here: https://accounts.google.com/DisplayUnlockCaptcha")
        print(e)

def send_email_verification(sid,user_email,EMAIL_ID,PASSWORD):
    send_email(
        EMAIL_ID=EMAIL_ID, 
        PASSWORD=PASSWORD, 
        to=[user_email], 
        subject=f"Abrutech [{sid}]: Email Verification",
        body= (
            "Dear user,\n\n"
            f"Your email '{user_email}' was used to create a session on our traffic video analysis service. "
            "If it is you, kindly enter the following session-id in abrutech.com to validate the session. \n\n"
            f"Session ID: {sid} \n\n"
            "If you did not create a session, kindly ignore this mail. \n\n"
            "Regards\n"
            "abrutech team\n"
            "abrutech.com"
            ))

def send_email_start(sid,user_email,filenames_str,urls_str,EMAIL_ID,PASSWORD):
    send_email(
      EMAIL_ID=EMAIL_ID, 
      PASSWORD=PASSWORD, 
      to=[user_email, 'abrutech.drive@gmail.com'], 
      subject=f"Abrutech [{sid}]: Session started",
      body= (
        "Dear user,\n\n"
        f"Your session has started and your files/streams ({filenames_str}) are being processed. "
        "You can close our website and the process will continue in the background. "
        f"At any time, you can visit our website at abrutech.com and enter your session-id: {sid} to "
        "monitor the progress.\n\n"
        f"Analytics information is also being updated on the following sheet(s):{urls_str}\n\n"
        "You will be notified when the process is completed. Feel free to contact us with the session-id for any assistance. \n\n"
        "Regards\n"
        "abrutech team\n"
        "www.abrutech.com"
        ))

def send_email_complete(sid,user_email,urls_str,EMAIL_ID,PASSWORD):
    send_email(
      EMAIL_ID=EMAIL_ID, 
      PASSWORD=PASSWORD, 
      to=[user_email, 'abrutech.drive@gmail.com'], 
      subject=f"Abrutech [{sid}]: Session completed",
      body= (
        "Dear user,\n\n"
        f"Your session: {sid} has completed and your files have been analysed. "
        f"Results are avaialble as the following sheet(s):{urls_str}\n\n"
        "Thank you for using our service. Feel free to contact us with the session-id for any assistance. \n\n"
        "Regards\n"
        "abrutech team\n"
        "www.abrutech.com"
        ))

if __name__ == "__main__":
    send_email(
        EMAIL_ID="info@abrutech.com",
        PASSWORD="@bRuT3ChNC",
        to=["abarajithan07@gmail.com", "abarajithan79@gmail.com"],
        subject="This is title",
        body="line1 \n line2 \n link: www.google.com"
        )
