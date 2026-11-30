"""Envío de correo por SMTP. En desarrollo se usa Mailpit (servidor de pruebas)."""
import os
import smtplib
from email.message import EmailMessage


class CorreoSMTP:
    def __init__(self):
        self.host = os.getenv("SMTP_HOST", "localhost")
        self.puerto = int(os.getenv("SMTP_PORT", "1025"))
        self.remitente = os.getenv("SMTP_FROM", "smarthome@commandflow.local")

    def enviar(self, destinatario: str, mensaje: str) -> None:
        correo = EmailMessage()
        correo["From"] = self.remitente
        correo["To"] = destinatario
        correo["Subject"] = "Notificación de SmartHome"
        correo.set_content(mensaje)
        with smtplib.SMTP(self.host, self.puerto, timeout=5) as smtp:
            smtp.send_message(correo)
