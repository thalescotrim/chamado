from datetime import datetime

from flask_login import UserMixin
from sqlalchemy import DateTime

from database import db


class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuario'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    nome = db.Column(db.String(120))
    sobrenome = db.Column(db.String(120))
    telefone = db.Column(db.String(20))
    precisa_trocar_senha = db.Column(db.Boolean, default=False, nullable=False)

    chamados = db.relationship('Chamado', backref='usuario', lazy=True)
    comentarios = db.relationship('Comentario', backref='autor', lazy=True)

    @property
    def nome_exibicao(self):
        nome = ' '.join(filter(None, [self.nome, self.sobrenome])).strip()
        return nome or self.username


class Chamado(db.Model):
    __tablename__ = 'chamado'

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False, index=True)
    data = db.Column(DateTime, nullable=False, default=datetime.now, index=True)
    urgencia = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='Pendente', index=True)
    descricao = db.Column(db.Text, nullable=False)
    atualizado_em = db.Column(DateTime, nullable=True)

    comentarios = db.relationship(
        'Comentario', backref='chamado', lazy=True,
        cascade='all, delete-orphan', order_by='Comentario.data'
    )
    historico = db.relationship(
        'HistoricoChamado', backref='chamado', lazy=True,
        cascade='all, delete-orphan', order_by='HistoricoChamado.data'
    )


class Comentario(db.Model):
    __tablename__ = 'comentario'

    id = db.Column(db.Integer, primary_key=True)
    chamado_id = db.Column(db.Integer, db.ForeignKey('chamado.id'), nullable=False, index=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    data = db.Column(DateTime, nullable=False, default=datetime.now)


class HistoricoChamado(db.Model):
    __tablename__ = 'historico_chamado'

    id = db.Column(db.Integer, primary_key=True)
    chamado_id = db.Column(db.Integer, db.ForeignKey('chamado.id'), nullable=False, index=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=True)
    acao = db.Column(db.String(200), nullable=False)
    data = db.Column(DateTime, nullable=False, default=datetime.now)

    usuario = db.relationship('Usuario', foreign_keys=[usuario_id])


class SolicitacaoSenha(db.Model):
    __tablename__ = 'solicitacoes_senha'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False)
    motivo = db.Column(db.Text, nullable=False)
    celular = db.Column(db.String(20), nullable=False)
    data = db.Column(DateTime, nullable=False, default=datetime.now)
