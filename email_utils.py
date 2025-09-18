import smtplib
from email.mime.text import MIMEText

def enviar_email_chamado(destinatario, assunto, mensagem):
    remetente = "thales@goialli.com.br" # e-mail que recebe
    senha = "goialli"                   # senha do e-mail

    msg = MIMEText(mensagem, 'plain', 'utf-8')
    msg['Subject'] = assunto
    msg['From'] = remetente
    msg['To'] = destinatario

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(remetente, senha)
            server.sendmail(remetente, destinatario, msg.as_string())
        return True
    except Exception as e:
        print(f"Erro ao enviar e-mail: {e}")
        return False
