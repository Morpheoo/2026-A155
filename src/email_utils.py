import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate, make_msgid
import os
import streamlit as st

def send_verification_email(to_email, code):
    """
    Sends a verification code to the specified email address.
    Returns (True, Message) if successful, (False, Error) otherwise.
    """
    # Configuration
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    
    from dotenv import load_dotenv
    load_dotenv(override=False)
    sender_email = os.environ.get("GMAIL_SENDER_EMAIL", "").strip()
    
    # We try to get the password from Streamlit secrets or env var
    try:
        sender_password = st.secrets.get("GMAIL_APP_PASSWORD", os.environ.get("GMAIL_APP_PASSWORD", "")).strip()
    except:
        sender_password = os.environ.get("GMAIL_APP_PASSWORD", "").strip()
    
    placeholders = {
        "",
        "your_email@gmail.com",
        "tu_email@gmail.com",
        "your_app_password",
        "tu_app_password",
    }
    if sender_email in placeholders or sender_password in placeholders:
        return False, "El servicio de correo SMTP no está configurado."

    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = to_email
        msg['Subject'] = "Código de verificación - TT Ratones 2026"
        msg['Date'] = formatdate(localtime=False)
        msg['Message-ID'] = make_msgid(domain=sender_email.rsplit("@", 1)[-1])

        body = f"""
        <html>
          <body>
            <h2>Verificación de cuenta</h2>
            <p>Hola,</p>
            <p>Tu código de verificación para el prototipo para análisis automatizado y visualización de comportamiento de especímenes en modelos de ansiedad es:</p>
            <h1 style="color: #2e7d32; font-size: 32px;">{code}</h1>
            <p>Ingresa este código en la aplicación para activar tu cuenta.</p>
            <p>Si no solicitaste este código, ignora este mensaje.</p>
          </body>
        </html>
        """
        msg.attach(MIMEText(body, 'html'))

        # Connect to server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        text = msg.as_string()
        server.sendmail(sender_email, to_email, text)
        server.quit()
        
        return True, f"Correo enviado. Gmail aceptó el mensaje {msg['Message-ID']}."
        
    except Exception as e:
        return False, f"Error al enviar correo: {e}"
