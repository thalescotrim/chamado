from flask_login import UserMixin
from database import db
from sqlalchemy import DateTime

class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuario'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    nome = db.Column(db.String(120), nullable=True)
    sobrenome = db.Column(db.String(120), nullable=True)
    telefone = db.Column(db.String(20), nullable=True)
    precisa_trocar_senha = db.Column(db.Boolean, default=False)

    chamados = db.relationship('Chamado', backref='usuario', lazy=True)


class Chamado(db.Model):
    __tablename__ = 'chamado'

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    data = db.Column(DateTime, nullable=False)  # <- aqui é datetime real agora
    urgencia = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='Pendente')
    descricao = db.Column(db.Text, nullable=False)



class SolicitacaoSenha(db.Model):
    __tablename__ = 'solicitacoes_senha'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False)
    motivo = db.Column(db.Text, nullable=False)
    celular = db.Column(db.String(20), nullable=False)
    data = db.Column(DateTime, nullable=False)  # também DateTime
