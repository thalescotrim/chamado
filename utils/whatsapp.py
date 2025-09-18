# utils/whatsapp.py
import os
from twilio.rest import Client
from dotenv import load_dotenv

def enviar_whatsapp(numero_destino, nova_senha):
    load_dotenv()

    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    whatsapp_from = os.getenv("TWILIO_WHATSAPP_FROM")

    client = Client(account_sid, auth_token)

    corpo = f"Olá, como você está?\n Espero que esteja bem.\n Venho comunicar que a sua senha do site http://127.0.0.1:5000/ foi alterada.\n Nova senha: {nova_senha}"

    mensagem = client.messages.create(
        from_=whatsapp_from,
        body=corpo,
        to=f"whatsapp:{numero_destino}"
    )

    return mensagem.sid
