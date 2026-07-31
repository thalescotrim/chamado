from datetime import datetime
import os
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import func

from database import db
from models import Usuario, SolicitacaoSenha
from utils.bcrypt_instance import bcrypt  # novo local correto

notificacoes_lidas = {}

auth_bp = Blueprint('auth', __name__)

# NOVO USUÁRIO
@auth_bp.route('/registro', methods=['GET', 'POST'])
def novoUsuario():
    
    erro = None
    
    if request.method == 'POST':
        username = request.form['username'].strip()
        username = username[0].upper() + username[1:] # Primeira letra maiúscula
        
        senha = request.form['password']
        confirmar = request.form['confirmar']
        celular = ''.join(filter(str.isdigit, request.form['celular']))
        
        if senha != confirmar:
            flash("Senhas não são iguais!", "erro")
            return redirect(url_for('auth.novoUsuario'))

        if Usuario.query.filter_by(username=username).first():
            flash("Usuário já existente.", "erro")
            return redirect(url_for('auth.novoUsuario'))

        senha_hash = bcrypt.generate_password_hash(senha).decode('utf-8')
        novo_usuario = Usuario(
            username=username,
            password_hash=senha_hash,
            telefone=celular,
            is_admin=False)

        try:
            db.session.add(novo_usuario)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            erro = "Erro ao registrar o usuário."
            print("Erro ao registrar:", e)
            return render_template('novoUsuario.html', erro=erro)

        flash("Usuário criado com sucesso!", "sucesso")
        return redirect(url_for('auth.login'))

    return render_template('novoUsuario.html') 


# LOGIN 
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    erro = None
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        
        # Consulta ignorando maiúsculas/minúsculas
        user = Usuario.query.filter(func.lower(Usuario.username) == username.lower()).first()   
        

        if not user:
            erro = "Usuário não encontrado"
        else:
            senha_valida = bcrypt.check_password_hash(user.password_hash, password)
            senha_admin_temporaria = (
                user.is_admin
                and password == os.getenv('ADMIN_PASSWORD', 'admin123')
            )
            if not senha_valida and not senha_admin_temporaria:
                erro = "Usuário ou senha inválida"
            else:
                if senha_admin_temporaria and not senha_valida:
                    user.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
                    user.precisa_trocar_senha = True
                    db.session.commit()
                login_user(user)
                return redirect(url_for('chamados.index'))

    return render_template('login.html', erro=erro)


# RECUPERAR SENHA
@auth_bp.route('/esqueci_senha', methods=['GET', 'POST'])
def esqueci_senha():
    mensagem = None
    if request.method == 'POST':
        username = request.form['username']
        motivo = request.form['motivo']
        celular = ''.join(filter(str.isdigit, request.form['celular']))

        nova_solicitacao = SolicitacaoSenha(
            username=username,
            motivo=motivo,
            celular=celular,
            data=datetime.now()
        )

        db.session.add(nova_solicitacao)
        db.session.commit()
        mensagem = "Solicitação enviada com sucesso."

    return render_template('esqueciSenha.html', mensagem=mensagem)


# TROCAR SENHA DE USUÁRIO
@auth_bp.route('/trocar_senha_usuario', methods=['POST'])
@login_required
def trocar_senha_usuario():
    if not current_user.is_admin:
        return "Acesso negado", 403

    username = request.form['username']
    nova_senha = request.form['nova_senha']

    usuario = Usuario.query.filter_by(username=username).first()
    if usuario:
        usuario.password_hash = bcrypt.generate_password_hash(nova_senha).decode('utf-8')
        usuario.precisa_trocar_senha = True
        db.session.commit()

    return redirect(url_for('auth.listar_usuarios'))


# PRÓPRIO USUÁRIO TROCAR SENHA
@auth_bp.route('/trocar_senha_modal', methods=['POST'])
@login_required
def trocar_senha_modal():
        
    nova_senha = request.form.get('nova_senha')
    confirmar_senha = request.form.get('confirmar_senha')
    
    erro_senha = None
    

    if nova_senha != confirmar_senha:
        flash("As senhas não coincidem.", "danger")
        return redirect(url_for('chamados.index'))
    

    # Atualiza senha e remove flag
    current_user.password_hash = bcrypt.generate_password_hash(nova_senha).decode('utf-8')
    current_user.precisa_trocar_senha = False
    db.session.commit()
    
    # Recarrega o current_user com os dados atualizados do banco
    login_user(current_user, fresh=True)

    flash("Senha alterada com sucesso!", "success")
    return redirect(url_for('chamados.index'))




# ALTERAR STATUS DE ADMIN
@auth_bp.route('/alterar_status_admin', methods=['POST'])
@login_required
def alterar_status_admin():
    if not current_user.is_admin:
        flash("Acesso negado: apenas administradores podem alterar permissões.", "error")
        return redirect(url_for('auth.listar_usuarios'))

    username = request.form.get('username')
    is_admin_str = request.form.get('is_admin')

    usuario = Usuario.query.filter_by(username=username).first()

    if not usuario:
        flash(f"Usuário '{username}' não encontrado.", "error")
        return redirect(url_for('auth.listar_usuarios'))

    # Impede que o próprio usuário remova seu próprio status de admin
    if usuario.username == current_user.username and is_admin_str == "False":
        flash("Você não pode remover seu próprio acesso de administrador.", "error")
        return redirect(url_for('auth.listar_usuarios'))

    usuario.is_admin = (is_admin_str == "True")
    db.session.commit()

    flash(f"Permissão de administrador atualizada para o usuário '{username}'.", "success")
    return redirect(url_for('auth.listar_usuarios'))




# LISTAR SOLICITAÇÕES DE SENHA ( APENAS ADMIN )
@auth_bp.route('/solicitacoes_senha')
@login_required
def solicitacoes_senha():    
    if not current_user.is_admin:
        return "Acesso negado", 403
    
    page     = request.args.get('pagina', 1, type=int)
    per_page = 8
    busca    = request.args.get('busca', '')
    query    = SolicitacaoSenha.query.order_by(SolicitacaoSenha.data.desc())

    paginacao    = query.paginate(page=page, per_page=per_page, error_out=False)
    solicitacoes = paginacao.items
    
    
    
    # ------------- CONVERTER datetime ------------- #
    for s in paginacao.items:
        if isinstance(s.data, str):
            try:
                s.data = datetime.strptime(s.data, '%Y-%m-%d %H:%M:%S.%f')
            except ValueError:
                s.data = datetime.strptime(s.data, '%Y-%m-%d %H:%M:%S')
    
    return render_template(
        'solicitacoes_senha.html',
        solicitacoes=solicitacoes,
        paginacao=paginacao,
        busca=busca
    )
    

# EXCLUIR UMA SOLICITAÇÃO DE SENHA
@auth_bp.route('/excluir_solicitacao', methods=['POST'])
@login_required
def excluir_solicitacao():
    if not current_user.is_admin:
        return "Acesso negado", 403

    solicitacao_id = request.form.get('id', type=int)
    if solicitacao_id is None:
        flash('ID não enviado', 'error')
        return redirect(request.referrer or url_for('auth.solicitacoes_senha'))
    
    solicitacao = db.session.get(SolicitacaoSenha, solicitacao_id)
    if solicitacao:
        db.session.delete(solicitacao)
        db.session.commit()
        flash('Solicitação excluída com sucesso', 'sucess')
    else:
        flash('Solicitação não encontrada', 'error')
        
    pagina_atual = request.args.get('pagina', type=int)
    return redirect(url_for('auth.solicitacoes_senha', pagina=pagina_atual))


# LISTAR TODOS OS USUÁRIOS
@auth_bp.route('/usuarios')
@login_required
def listar_usuarios():
    if not current_user.is_admin:
        return redirect(url_for('chamados.index', erro_permissao="Você não tem permissão para acessar"))

    usuarios = Usuario.query.all()
    return render_template('listarUsuarios.html', usuarios=usuarios)


# EXCLUIR USUÁRIO
@auth_bp.route('/excluir_usuario', methods=['POST'])
@login_required
def excluir_usuario():
    if not current_user.is_admin:
        flash("Acesso negado: apenas administradores podem excluir usuários.", "error")
        return redirect(url_for('auth.listar_usuarios'))

    username = request.form['username']

    if username == current_user.username:
        flash("Você não pode excluir a si mesmo.", "error")
        return redirect(url_for('auth.listar_usuarios'))

    usuario = Usuario.query.filter_by(username=username).first()

    if not usuario:
        flash(f"Usuário ' {username} ' não encontrado.", "error")
        return redirect(url_for('auth.listar_usuarios'))

    if usuario.chamados:
        flash(f"Usuário ' {username} ' possui chamados e não pode ser excluído.", "error")
        return redirect(url_for('auth.listar_usuarios'))

    db.session.delete(usuario)
    db.session.commit()
    flash(f"Usuário ' {username} ' excluído com sucesso.", "success")
    return redirect(url_for('auth.listar_usuarios'))


# LOGOUT
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

