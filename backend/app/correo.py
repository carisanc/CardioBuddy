"""Envío del aviso por correo. Tres modos, según lo que haya en el entorno:

1. API HTTP de Resend  (CB_RESEND_API_KEY)  → funciona aunque la red bloquee SMTP.
2. SMTP                (CB_SMTP_HOST)      → Gmail, Outlook, etc.
3. Simulado            (nada configurado)  → solo deja el aviso en el registro.

Las variables se leen al enviar, así que el .env se puede cargar antes.
"""
import json
import logging
import os
import smtplib
import urllib.error
import urllib.request
from email.message import EmailMessage

log = logging.getLogger("cardiobuddy")


def modo() -> str:
    if os.getenv("CB_RESEND_API_KEY"):
        return "resend"
    if os.getenv("CB_SMTP_HOST"):
        return "smtp"
    return "simulado"


def _remitente() -> str:
    return os.getenv("CB_MAIL_FROM") or os.getenv("CB_SMTP_USER") or "CardioBuddy <onboarding@resend.dev>"


def _por_resend(destino: str, asunto: str, cuerpo: str) -> None:
    req = urllib.request.Request(
        os.getenv("CB_RESEND_URL", "https://api.resend.com/emails"),
        data=json.dumps({"from": _remitente(), "to": [destino], "subject": asunto, "text": cuerpo}).encode(),
        headers={"Authorization": "Bearer " + os.environ["CB_RESEND_API_KEY"],
                 "Content-Type": "application/json",
                 "User-Agent": "cardiobuddy/1.0"},  # sin User-Agent, Resend responde 403
        method="POST")
    try:
        urllib.request.urlopen(req, timeout=15).read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Resend respondió {e.code}: {e.read().decode(errors='replace')[:300]}") from None


def _por_smtp(destino: str, asunto: str, cuerpo: str) -> None:
    host = os.environ["CB_SMTP_HOST"]
    puerto = int(os.getenv("CB_SMTP_PORT", "587"))
    usuario, clave = os.getenv("CB_SMTP_USER", ""), os.getenv("CB_SMTP_PASS", "")
    m = EmailMessage()
    m["From"], m["To"], m["Subject"] = _remitente(), destino, asunto
    m.set_content(cuerpo)
    if puerto == 465:
        s = smtplib.SMTP_SSL(host, puerto, timeout=15)
    else:
        s = smtplib.SMTP(host, puerto, timeout=15)
        s.ehlo()
        if s.has_extn("starttls"):
            s.starttls()
            s.ehlo()
    with s:
        if usuario and s.has_extn("auth"):
            s.login(usuario, clave)
        s.send_message(m)


def enviar_o_fallar(destino: str, asunto: str, cuerpo: str) -> str:
    """Envía y devuelve el modo usado. Lanza la excepción real si falla (para el script de prueba)."""
    m = modo()
    if m == "resend":
        _por_resend(destino, asunto, cuerpo)
    elif m == "smtp":
        _por_smtp(destino, asunto, cuerpo)
    return m


def enviar_correo(destino: str, asunto: str, cuerpo: str) -> bool:
    """True si el correo salió de verdad; False si fue simulado o falló (nunca detiene el monitoreo)."""
    if modo() == "simulado":
        log.info("AVISO SIMULADO a %s: %s", destino, asunto)
        return False
    try:
        enviar_o_fallar(destino, asunto, cuerpo)
        log.info("Correo enviado a %s", destino)
        return True
    except Exception as e:
        log.error("No se pudo enviar el correo (%s): %s", modo(), e)
        return False
