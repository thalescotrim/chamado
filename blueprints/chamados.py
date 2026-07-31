import io
import os
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required
from flask_mail import Message
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from sqlalchemy import or_

from database import db
from models import Chamado, Comentario, HistoricoChamado, SolicitacaoSenha, Usuario
from utils.mail_instance import mail

chamados_bp = Blueprint('chamados', __name__)
STATUS_VALIDOS = {'Pendente', 'Em Andamento', 'Concluído'}
URGENCIAS_VALIDAS = {'Baixa', 'Média', 'Alta'}


def _pode_ver(chamado):
    return current_user.is_admin or chamado.usuario_id == current_user.id


def _registrar_historico(chamado, acao):
    db.session.add(HistoricoChamado(
        chamado_id=chamado.id,
        usuario_id=current_user.id,
        acao=acao,
        data=datetime.now(),
    ))


def _query_visivel():
    query = Chamado.query
    if not current_user.is_admin:
        query = query.filter_by(usuario_id=current_user.id)
    return query


@chamados_bp.route('/')
@login_required
def index():
    busca = request.args.get('busca', '').strip()
    status = request.args.get('status', '').strip()
    pagina = request.args.get('pagina', 1, type=int)

    query = _query_visivel()
    if busca:
        try:
            busca_id = int(busca)
        except ValueError:
            busca_id = -1
        query = query.join(Chamado.usuario).filter(or_(
            Chamado.id == busca_id,
            Usuario.username.ilike(f'%{busca}%'),
            Chamado.descricao.ilike(f'%{busca}%'),
        ))
    if status in STATUS_VALIDOS:
        query = query.filter(Chamado.status == status)

    paginacao = query.order_by(Chamado.data.desc()).paginate(
        page=pagina, per_page=10, error_out=False
    )

    base = _query_visivel()
    metricas = {
        'total': base.count(),
        'pendentes': base.filter_by(status='Pendente').count(),
        'andamento': base.filter_by(status='Em Andamento').count(),
        'concluidos': base.filter_by(status='Concluído').count(),
        'altos': base.filter_by(urgencia='Alta').filter(Chamado.status != 'Concluído').count(),
    }
    notificacoes = []
    if current_user.is_admin:
        if metricas['pendentes']:
            notificacoes.append(f"{metricas['pendentes']} chamado(s) aguardando atendimento.")
        solicitacoes = SolicitacaoSenha.query.count()
        if solicitacoes:
            notificacoes.append(f"{solicitacoes} solicitação(ões) de redefinição de senha.")

    return render_template(
        'index.html', chamados=paginacao.items, paginacao=paginacao,
        metricas=metricas, notificacoes=notificacoes, busca=busca, status_filtro=status,
        precisa_trocar_senha=current_user.precisa_trocar_senha,
    )


@chamados_bp.route('/chamado/<int:chamado_id>')
@login_required
def detalhe_chamado(chamado_id):
    chamado = db.get_or_404(Chamado, chamado_id)
    if not _pode_ver(chamado):
        return render_template('403.html'), 403
    return render_template('detalheChamado.html', chamado=chamado)


@chamados_bp.route('/chamado/<int:chamado_id>/comentar', methods=['POST'])
@login_required
def comentar(chamado_id):
    chamado = db.get_or_404(Chamado, chamado_id)
    if not _pode_ver(chamado):
        return render_template('403.html'), 403
    mensagem = request.form.get('mensagem', '').strip()
    if len(mensagem) < 2:
        flash('Escreva uma mensagem válida.', 'error')
        return redirect(url_for('chamados.detalhe_chamado', chamado_id=chamado.id))
    if len(mensagem) > 2000:
        flash('O comentário deve ter no máximo 2.000 caracteres.', 'error')
        return redirect(url_for('chamados.detalhe_chamado', chamado_id=chamado.id))

    db.session.add(Comentario(
        chamado_id=chamado.id, usuario_id=current_user.id,
        mensagem=mensagem, data=datetime.now()
    ))
    chamado.atualizado_em = datetime.now()
    _registrar_historico(chamado, 'Adicionou um comentário')
    db.session.commit()
    flash('Comentário enviado.', 'success')
    return redirect(url_for('chamados.detalhe_chamado', chamado_id=chamado.id))


@chamados_bp.route('/novo', methods=['GET', 'POST'])
@login_required
def novo_chamado():
    if request.method == 'POST':
        urgencia = request.form.get('urgencia', '')
        descricao = request.form.get('descricao', '').strip()
        if urgencia not in URGENCIAS_VALIDAS:
            return render_template('novoChamado.html', erro='Selecione uma urgência válida.')
        if not 10 <= len(descricao) <= 1500:
            return render_template('novoChamado.html', erro='A descrição deve ter entre 10 e 1.500 caracteres.')

        chamado = Chamado(
            usuario_id=current_user.id, data=datetime.now(), urgencia=urgencia,
            descricao=descricao, status='Pendente', atualizado_em=datetime.now()
        )
        db.session.add(chamado)
        db.session.flush()
        _registrar_historico(chamado, 'Chamado criado')
        db.session.commit()
        _enviar_email_novo_chamado(chamado)
        flash(f'Chamado #{chamado.id} criado com sucesso.', 'success')
        return redirect(url_for('chamados.detalhe_chamado', chamado_id=chamado.id))
    return render_template('novoChamado.html')


def _enviar_email_novo_chamado(chamado):
    destinatario = os.getenv('SUPPORT_EMAIL')
    if not destinatario or not os.getenv('MAIL_USERNAME'):
        return
    try:
        msg = Message(
            subject=f'Novo chamado #{chamado.id} — {chamado.urgencia}',
            recipients=[destinatario],
            body=(f'Usuário: {current_user.username}\nUrgência: {chamado.urgencia}\n'
                  f'Data: {chamado.data:%d/%m/%Y %H:%M}\n\n{chamado.descricao}')
        )
        mail.send(msg)
    except Exception as exc:
        print(f'[email] Não foi possível enviar: {exc}')


@chamados_bp.route('/alterar_status', methods=['POST'])
@login_required
def alterar_status():
    if not current_user.is_admin:
        return render_template('403.html'), 403
    chamado = db.get_or_404(Chamado, request.form.get('id', type=int))
    novo_status = request.form.get('status', '')
    if novo_status not in STATUS_VALIDOS:
        flash('Status inválido.', 'error')
    elif chamado.status != novo_status:
        anterior = chamado.status
        chamado.status = novo_status
        chamado.atualizado_em = datetime.now()
        _registrar_historico(chamado, f'Alterou o status de {anterior} para {novo_status}')
        db.session.commit()
        flash('Status atualizado.', 'success')
    destino = request.form.get('next')
    return redirect(destino or url_for('chamados.index'))


@chamados_bp.route('/excluir', methods=['POST'])
@login_required
def excluir_chamado():
    if not current_user.is_admin:
        return render_template('403.html'), 403
    chamado = db.get_or_404(Chamado, request.form.get('id', type=int))
    db.session.delete(chamado)
    db.session.commit()
    flash('Chamado excluído.', 'success')
    return redirect(url_for('chamados.index'))


@chamados_bp.route('/relatorio', methods=['GET', 'POST'])
@login_required
def relatorio():
    if not current_user.is_admin:
        return render_template('403.html'), 403
    mes = int(request.values.get('mes', 0))
    ano = int(request.values.get('ano', datetime.now().year))
    usuario = request.values.get('usuario', '0')
    pagina = request.args.get('pagina', 1, type=int)
    query = Chamado.query.filter(db.extract('year', Chamado.data) == ano)
    if mes:
        query = query.filter(db.extract('month', Chamado.data) == mes)
    if usuario != '0':
        query = query.join(Usuario).filter(Usuario.username == usuario)
    paginacao = query.order_by(Chamado.data.desc()).paginate(page=pagina, per_page=10, error_out=False)
    return render_template('relatorio.html', chamados=paginacao.items, paginacao=paginacao,
                           mes=mes, ano=ano, usuarios=Usuario.query.order_by(Usuario.username).all(),
                           usuario_selecionado=usuario)


def _excel(chamados, titulo):
    wb = Workbook()
    ws = wb.active
    ws.title = titulo[:31]
    headers = ['ID', 'Usuário', 'Data', 'Urgência', 'Status', 'Descrição']
    ws.append(headers)
    header_fill = PatternFill('solid', fgColor='172033')
    side = Side(style='thin', color='D9E0EA')
    border = Border(left=side, right=side, top=side, bottom=side)
    for cell in ws[1]:
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
    for chamado in chamados:
        ws.append([chamado.id, chamado.usuario.username, chamado.data.strftime('%d/%m/%Y %H:%M'),
                   chamado.urgencia, chamado.status, chamado.descricao])
    for row in ws.iter_rows():
        for cell in row:
            cell.border = border
            cell.alignment = Alignment(vertical='top', wrap_text=True)
    for idx, width in enumerate([10, 22, 20, 14, 18, 65], 1):
        ws.column_dimensions[get_column_letter(idx)].width = width
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output


@chamados_bp.route('/relatorio/excel')
@login_required
def relatorio_excel():
    if not current_user.is_admin:
        return render_template('403.html'), 403
    mes = request.args.get('mes', 0, type=int)
    ano = request.args.get('ano', datetime.now().year, type=int)
    usuario = request.args.get('usuario', '0')
    query = Chamado.query.filter(db.extract('year', Chamado.data) == ano)
    if mes:
        query = query.filter(db.extract('month', Chamado.data) == mes)
    if usuario != '0':
        query = query.join(Usuario).filter(Usuario.username == usuario)
    output = _excel(query.order_by(Chamado.data.desc()).all(), 'Relatório')
    return send_file(output, download_name=f'relatorio_chamados_{ano}.xlsx', as_attachment=True,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


@chamados_bp.route('/relatorio/todos_excel')
@login_required
def baixar_todos_excel():
    if not current_user.is_admin:
        return render_template('403.html'), 403
    output = _excel(Chamado.query.order_by(Chamado.data.desc()).all(), 'Todos os chamados')
    return send_file(output, download_name='relatorio_geral.xlsx', as_attachment=True,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
