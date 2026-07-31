import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, render_template
from flask_login import LoginManager
from sqlalchemy import inspect, text

from blueprints.api import api_bp
from blueprints.auth import auth_bp
from blueprints.chamados import chamados_bp
from database import db
from models import Usuario
from utils.bcrypt_instance import bcrypt
from utils.mail_instance import mail

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')


def create_app():
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv('SECRET_KEY', 'dev-change-this-key'),
        SQLALCHEMY_DATABASE_URI=os.getenv(
            'DATABASE_URL',
            f"sqlite:///{BASE_DIR / 'instance' / 'banco.sqlite'}",
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        MAIL_SERVER=os.getenv('MAIL_SERVER', 'smtp.gmail.com'),
        MAIL_PORT=int(os.getenv('MAIL_PORT', '587')),
        MAIL_USE_TLS=os.getenv('MAIL_USE_TLS', 'true').lower() == 'true',
        MAIL_USERNAME=os.getenv('MAIL_USERNAME'),
        MAIL_PASSWORD=os.getenv('MAIL_PASSWORD'),
        MAIL_DEFAULT_SENDER=os.getenv('MAIL_DEFAULT_SENDER'),
    )

    (BASE_DIR / 'instance').mkdir(exist_ok=True)
    db.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Faça login para continuar.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(Usuario, int(user_id))

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(chamados_bp)
    app.register_blueprint(api_bp)

    @app.errorhandler(400)
    def erro_400(_):
        return render_template('400.html'), 400

    @app.errorhandler(403)
    def erro_403(_):
        return render_template('403.html'), 403

    @app.errorhandler(404)
    def erro_404(_):
        return render_template('404.html'), 404

    with app.app_context():
        db.create_all()
        _migrate_database()
        _ensure_admin()

    return app


def _migrate_database():
    """Aplica migrações simples necessárias em bancos antigos.

    O SQLAlchemy cria tabelas ausentes, mas não adiciona colunas novas em
    tabelas que já existem. Esta rotina mantém os dados existentes e adiciona
    somente o que estiver faltando.
    """
    inspector = inspect(db.engine)
    if 'usuario' not in inspector.get_table_names():
        return

    colunas_usuario = {coluna['name'] for coluna in inspector.get_columns('usuario')}

    if 'precisa_trocar_senha' not in colunas_usuario:
        dialect = db.engine.dialect.name
        if dialect == 'sqlite':
            sql = 'ALTER TABLE usuario ADD COLUMN precisa_trocar_senha BOOLEAN NOT NULL DEFAULT 0'
        elif dialect in {'mysql', 'mariadb'}:
            sql = 'ALTER TABLE usuario ADD COLUMN precisa_trocar_senha TINYINT(1) NOT NULL DEFAULT 0'
        else:
            sql = 'ALTER TABLE usuario ADD COLUMN precisa_trocar_senha BOOLEAN NOT NULL DEFAULT FALSE'
        with db.engine.begin() as conexao:
            conexao.execute(text(sql))
        print('[setup] Banco atualizado: usuario.precisa_trocar_senha criada.')

    if 'chamado' in inspector.get_table_names():
        colunas_chamado = {coluna['name'] for coluna in inspector.get_columns('chamado')}
        if 'atualizado_em' not in colunas_chamado:
            dialect = db.engine.dialect.name
            tipo = 'DATETIME' if dialect in {'sqlite', 'mysql', 'mariadb'} else 'TIMESTAMP'
            with db.engine.begin() as conexao:
                conexao.execute(text(f'ALTER TABLE chamado ADD COLUMN atualizado_em {tipo}'))
            print('[setup] Banco atualizado: chamado.atualizado_em criada.')


def _ensure_admin():
    if Usuario.query.filter_by(is_admin=True).first():
        return
    username = os.getenv('ADMIN_USERNAME', 'admin')
    password = os.getenv('ADMIN_PASSWORD', 'admin123')
    admin = Usuario(
        username=username,
        password_hash=bcrypt.generate_password_hash(password).decode('utf-8'),
        nome='Administrador',
        is_admin=True,
        precisa_trocar_senha=True,
    )
    db.session.add(admin)
    db.session.commit()
    print(f'[setup] Administrador criado: {username}')


app = create_app()

if __name__ == '__main__':
    app.run(
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', '5000')),
        debug=os.getenv('FLASK_DEBUG', 'false').lower() == 'true',
    )
