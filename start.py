from flask import Flask, render_template
from flask_login import LoginManager
from utils.bcrypt_instance import bcrypt
from utils.mail_instance import mail
from database import db
from models import Usuario
from blueprints.auth import auth_bp
from blueprints.chamados import chamados_bp
from blueprints.api import api_bp


app = Flask(__name__)
app.secret_key = 'chave-secreta-ti123'  # Idealmente, use variável de ambiente em produção


# === CONEXÃO COM BANCO DE DADOS ===
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:Thalesedu05%40@localhost/chamado_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# === CONFIGURAÇÕES EMAIL ===
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'chamados.suportegoialli@gmail.com'
app.config['MAIL_PASSWORD'] = 'sagrfnpyanzlhshw'
app.config['MAIL_DEFAULT_SENDER'] = 'chamados.suportegoialli@gmail.com'


# === INICIALIZAÇÕES ===
db.init_app(app)
bcrypt.init_app(app)
mail.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'


# === LOGIN MANAGER ===
@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))


# === BLUEPRINTS ===
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(chamados_bp)
app.register_blueprint(api_bp)


# HANDLERS DE ERRO ( CASO HOUVER ERRO FORA DO APP, EXECUTA OS HTML CRIADO/TEMPLATES )
@app.errorhandler(400)
def erro_400(e):
    return render_template('400.html'), 400

@app.errorhandler(403)
def erro_403(e):
    return render_template('403.html'), 403

@app.errorhandler(404)
def erro_404(e):
    return render_template('404.html'), 404


# === MAIN ===
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
