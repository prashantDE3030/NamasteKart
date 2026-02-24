import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import configparser
from util.logger import logger

class EmailSender:
    def __init__(self):
        self.config = configparser.ConfigParser()
        self.config.read('config.ini')
        self.passkey = self.config["email"]["passkey"]
        self.from_email = "mishra.prashant3030@gmail.com"
    def send_email(self, to_email, subject, body):
        try:
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.ehlo()
                server.starttls()
                server.ehlo()
                server.login(self.from_email, self.passkey)
                text = msg.as_string()
                server.sendmail(self.from_email, to_email, text)
                server.quit()
            logger.info("Email sent successfully!")
        except Exception as e:
            logger.error(f"Failed to send email: {e}")