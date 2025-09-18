from flask import Blueprint, render_template, request, redirect, url_for, Response, flash
from flask import send_file
from flask_login import login_required, current_user
from flask_mail import Message
from datetime import datetime
from sqlalchemy import or_
from openpyxl import Workbook
from email_utils import enviar_email_chamado
from openpyxl.styles import Font
import io
from models import Usuario, Chamado, SolicitacaoSenha
from database import db
from utils.mail_instance import mail
from models import Chamado, Usuario
from models import Chamado
from openpyxl.styles import Font, PatternFill
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import io

notificacoes_lidas = {}

chamados_bp = Blueprint('chamados', __name__)



# TELA DE INICIO DOS CHAMADOS (PAINEL DE CHAMADOS EM ABERTO)
@chamados_bp.route('/')                                     # cria uma rota
@login_required                                             # so permite se estiver logado
def index():                                                # define a função que vai ser executada quando o usuário acessar
    
    erro_permissao = request.args.get('erro_permissao')     #  verifica se veio algum erro de permissão na URL
    busca = request.args.get('busca', '').strip()           #  pega o que foi digitado no campo de busca.
    pagina = request.args.get('pagina', 1, type=int)        #  número da página atual (útil para paginação).
    por_pagina = 8                                          #  quantos chamados exibir por página (fixo em 8).

    if current_user.is_admin:   # se for admin, começa uma query para buscar chamados
        query = Chamado.query

        if busca:                   
            try:
                busca_id = int(busca)   # tenta converter o texto da busca em número (útil para buscar por ID).
            except ValueError:
                busca_id = None         # se não for número, busca_id vira None

            query = query.join(Chamado.usuario).filter(
                or_(
                    Chamado.usuario.has(Usuario.username.ilike(f'%{busca}%')),
                    Chamado.usuario_id == busca_id,
                    Chamado.id == busca_id
                    # Nome do usuário (ilike → busca sem diferenciar maiúscula/minúscula),
                    # ID do usuário,
                    # ID do chamado.
                )
            )
        # Paginação para Admin
        paginacao = query.order_by(Chamado.data.desc()).paginate(page=pagina, per_page=por_pagina, error_out=False)
        chamados_visiveis = paginacao.items

    else:
        # Usuário Comum: Só Vê os Próprios Chamados
        query = Chamado.query.filter_by(usuario_id=current_user.id)
        paginacao = query.order_by(Chamado.data.desc()).paginate(page=pagina, per_page=por_pagina, error_out=False)
        chamados_visiveis = paginacao.items          



    # ------------- CONVERTE c.data PARA DATETIME -------------- #
    for c in chamados_visiveis:
        if isinstance(c.data, str):
            try:
                c.data = datetime.strptime(c.data, '%Y-%m-%d %H:%M:%S.%f')
            except ValueError:
                c.data = datetime.strptime(c.data, '%Y-%m-%d %H:%M:%S')

    # ----------------- GERAR NOTIFICAÇÕES ----------------- #
    notificacoes = []

    if current_user.is_admin:   # admin: notifica novos chamados e solicitações de senhas.
        novos_chamados = Chamado.query.filter_by(status='Pendente').all()
        if novos_chamados:      # verifica chamados pendentes e adiciona uma notificação.
            notificacoes.append(f"TI: {len(novos_chamados)} chamado(s) pendente(s) aguardando ação.")

        # Verifica quantas solicitações de senha existem e gera notificação
        from models import SolicitacaoSenha
        solicitacoes = SolicitacaoSenha.query.all()
        if solicitacoes:
            notificacoes.append(f"TI: {len(solicitacoes)} solicitação(ões) de troca de senha.")

    else: # Usuário Comum: Notificação de status do proprio chamado
        chamados_user = Chamado.query.filter_by(usuario_id=current_user.id).all()
        for c in chamados_user:
            if c.status == 'Concluído':
                notificacoes.append(f"TI: Chamado #{c.id} foi concluído.")
            elif c.status == 'Em Andamento':
                notificacoes.append(f"TI: Chamado #{c.id} em andamento.")

    # ----------------- FILTRAR NOTIFICAÇÕES ( SINO ) JÁ LIDAS ----------------- #
    lidas = notificacoes_lidas.get(current_user.id, [])
    notificacoes_nao_lidas = [n for n in notificacoes if n not in lidas]
    tem_novidade = len(notificacoes_nao_lidas) > 0
    # notificacoes_lidas: é um dicionário onde as notificações já lidas por cada usuário são armazenadas.
    # notificacoes_nao_lidas: filtra as que ainda não foram vistas.
    # tem_novidade: vira True se houver novidade para exibir no "sino de notificações".


    return render_template(
        'index.html',
        chamados=chamados_visiveis,
        notificacoes=notificacoes_nao_lidas,
        tem_novidade=tem_novidade,
        erro_permissao=erro_permissao,
        paginacao=paginacao,
        precisa_trocar_senha=current_user.precisa_trocar_senha
    )
    




# DICIONARIO DE PALAVRAS PROIBIDAS
PALAVRAS_PROIBIDAS = [
    # Termos sexuais explícitos
    "sexo", "pornô", "pornografia", "pênis", "vagina", "boquete", "buceta", "xereca", "xota",
    "gozar", "gozada", "pau", "rola", "foder", "foda", "fodas", "fudido", "fudida", "transar", "pika",
    "masturbação", "punheta", "siririca", "anal", "oral", "safado", "safada", "tesão", "tarado", "tarada",
    "bunda", "rabo", "rabeta", "suruba", "orgasmo", "putaria", "pelado", "pelada", "nudismo", "nude", "nudes",

    # Ofensas / xingamentos
    "idiota", "imbecil", "burro", "otário", "otaria", "arrombado", "arrombada",
    "desgraçado", "desgraçada", "filho da puta", "filha da puta", "fdp", "escroto", "escrota",
    "besta", "merda", "bosta", "porra", "caralho", "cacete", "vai se foder", "vai tomar no cu",
    "corno", "corna", "vagabunda", "vagabundo", "canalha", "nojento", "nojenta",

    # Discriminação / preconceito
    "preto", "preto imundo", "macaco", "viadinho", "veado", "bicha", "boiola", "gorda", "gordo",
    "aleijado", "retardado", "mongol", "tardado", "deficiente", "aleijada", "maluco", "louco",
    "vadia", "puta", "crioulo", "nêgo", "neguinho", "neguinha", "favelado", "pobre de merda",

    # Palavras alternativas disfarçadas (variações comuns)
    "f0da", "f0der", "f0dase", "f*da", "f*dase", "p0rra", "c@ralho", "v@gina", "p3nis", "b*sta", "pik@",
    "vsf", "vai se ferrar", "vai se lascar", "vai pra merda", "vai à merda", "toma no c*", "pau no cu",
]

# ABRIR NOVO CHAMADO
@chamados_bp.route('/novo', methods=['GET', 'POST'])  # GET: abrir formulario, POST: enviar formulario.
@login_required  # garante que esteja logado
def novo_chamado():
    
    if request.method == 'POST':  # significa que o formulário de novo chamado foi enviado.
        
        urgencia = request.form['urgencia']
        descricao = request.form['descricao']
        data_criacao = datetime.now()

    
        # VERIFICAÇÃO DE PALAVRAS PROIBIDAS
        texto_lower = descricao.lower()
        if any(palavra in texto_lower for palavra in PALAVRAS_PROIBIDAS):
            erro = "Detectamos linguagem incompatível com as diretrizes do sistema de chamados. Por gentileza, revise o conteúdo informado"
            return render_template('novoChamado.html', erro=erro)

        

        chamado = Chamado(        # cria um novo chamado e já associa ao usuário atual.
            usuario_id=current_user.id,
            data=data_criacao,
            urgencia=urgencia,
            descricao=descricao,
            status='Pendente'
        )

        # Salvar no banco de dados
        db.session.add(chamado)
        db.session.commit()
        
        # Determinar cor com base na urgência
        if urgencia == 'Baixa':
            cor_urgencia = '#28a745'
        elif urgencia == 'Média':
            cor_urgencia = '#f0ad4e'
        else:
            cor_urgencia = '#d9534f'

        # Enviar chamado no e-mail thales@goialli.com
        try:
            msg = Message(
                subject=f"Novo Chamado de {current_user.username}",
                recipients=["thales@goialli.com.br"],
                html=f"""
                
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: auto; padding: 20px; border: 1px solid #eee; border-radius: 8px; background-color: #f9f9f9;">
            <h2 style="color: #333; border-bottom: 1px solid #ccc; padding-bottom: 10px;">🔧 Novo Chamado Criado</h2>
            
            <p><strong>Usuário:</strong> {current_user.username}</p>
            <p><strong>Urgência:</strong> <span style="font-weight:bold; color: {cor_urgencia};">{chamado.urgencia}</span></p>
            <p><strong>Descrição:</strong><br>{chamado.descricao.replace('\n', '<br>')}</p>
            <p><strong>Data de Abertura:</strong> {chamado.data.strftime('%d/%m/%Y %H:%M')}</p>

            <hr style="margin-top: 30px; margin-bottom: 10px;">
            <p style="font-size: 12px; color: #777;">Sistema automático de Chamados • Não responda este e-mail.</p>
        </div>

                     """
            )
            mail.send(msg)
        except Exception as e:
            print("Erro ao enviar e-mail.", e)

        flash('Chamado criado com sucesso!', 'sucesso')
            
        return redirect(url_for('chamados.index'))        
    

    return render_template('novoChamado.html')


# EXCLUIR CHAMADO 
@chamados_bp.route('/excluir', methods=['POST'])
@login_required
def excluir_chamado():
    if not current_user.is_admin:
        return "Apenas administradores podem excluir chamados.", 403

    chamado_id = int(request.form['id'])
    chamado = Chamado.query.get(chamado_id)
    if chamado:
        db.session.delete(chamado)
        db.session.commit()

    return redirect(url_for('chamados.index'))


# FILTRAR RELATÓRIO
@chamados_bp.route('/relatorio', methods=['GET', 'POST'])
@login_required
def relatorio():
    mes = int(request.form.get('mes', request.args.get('mes', 0)))  # mantém valor entre páginas
    ano = int(request.form.get('ano', request.args.get('ano', datetime.now().year)))
    usuario_selecionado = request.form.get('usuario', request.args.get('usuario', '0'))

    page = request.args.get('pagina', 1, type=int)
    per_page = 8

    query = Chamado.query

    if mes != 0:
        query = query.filter(
            db.extract('month', Chamado.data) == mes,
            db.extract('year', Chamado.data) == ano
        )
    else:
        query = query.filter(db.extract('year', Chamado.data) == ano)
        
    if usuario_selecionado != '0':
        query = query.join(Usuario).filter(Usuario.username == usuario_selecionado)

    paginacao = query.order_by(Chamado.data.desc()).paginate(page=page, per_page=per_page)
    
    usuarios = Usuario.query.order_by(Usuario.username).all()

    # ------------- CONVERTER datetime -------------#
    for c in paginacao.items:
        if isinstance(c.data, str):
            try:
                c.data = datetime.strptime(c.data, '%Y-%m-%d %H:%M:%S.%f')
            except ValueError:
                c.data = datetime.strptime(c.data, '%Y-%m-%d %H:%M:%S')

    return render_template(
        'relatorio.html',
        chamados=paginacao.items,
        paginacao=paginacao,
        mes=mes,
        ano=ano,
        usuarios=usuarios,
        usuario_selecionado=usuario_selecionado
    )



# EXPORTAR RELATÓRIO FILTRADO
@chamados_bp.route('/relatorio/excel')
@login_required
def relatorio_excel():
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl import Workbook

    mes = int(request.args.get('mes', 0))
    ano = int(request.args.get('ano', datetime.now().year))
    usuario = request.args.get('usuario', '0')

    # Construção da query com filtros
    query = Chamado.query

    if mes != 0:
        query = query.filter(
            db.extract('month', Chamado.data) == mes,
            db.extract('year', Chamado.data) == ano
        )
    else:
        query = query.filter(db.extract('year', Chamado.data) == ano)

    if usuario != '0':
        query = query.join(Usuario).filter(Usuario.username == usuario)

    chamados_filtrados = query.order_by(Chamado.data.desc()).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "Relatório"

    # Cabeçalho
    headers = ['ID Chamado', 'Usuário', 'Data', 'Urgência', 'Status', 'Descrição']
    ws.append(headers)

    # Estilo do cabeçalho
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")  # azul escuro
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    # Preencher dados
    for c in chamados_filtrados:
        ws.append([
            c.id,
            c.usuario.username if c.usuario else 'N/A',
            c.data.strftime("%d/%m/%Y %H:%M:%S"),
            c.urgencia,
            c.status,
            c.descricao
        ])

    # Formatação geral das células (centralizar e aplicar bordas)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=6):
        for cell in row:
            if cell.column == 6:  # Descrição
                cell.alignment = Alignment(horizontal="left", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border

    # Formatação das linhas alternadas
    fill_gray = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        if row[0].row % 2 == 0:  # linha par
            for cell in row:
                cell.fill = fill_gray

    # Coluna de urgência colorida
    urgencia_col = 4
    for row in ws.iter_rows(min_row=2, min_col=urgencia_col, max_col=urgencia_col):
        for cell in row:
            if cell.value == "Baixa":
                cell.fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")  # verde
            elif cell.value == "Média":
                cell.fill = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")  # laranja
            elif cell.value == "Alta":
                cell.fill = PatternFill(start_color="FF6347", end_color="FF6347", fill_type="solid")  # vermelho
                cell.font = Font(bold=True, color="FFFFFF")

    # Ajustar largura das colunas automaticamente
    for col in ws.columns:
        max_length = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max_length + 2

    # Exportar para download
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    if usuario != '0':
        nome_arquivo = f"relatorio_{usuario}_{mes}_{ano}.xlsx" if mes != 0 else f"relatorio_{usuario}_{ano}_todos.xlsx"
    else:
        nome_arquivo = f"relatorio_{mes}_{ano}.xlsx" if mes != 0 else f"relatorio_{ano}_todos.xlsx"

    return send_file(
        output,
        download_name=nome_arquivo,
        as_attachment=True,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )




# EXPORTAR TODOS OS CHAMADOS
@chamados_bp.route('/relatorio/todos_excel')
@login_required
def baixar_todos_excel():
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    chamados_todos = Chamado.query.all()

    wb = Workbook()
    ws = wb.active
    ws.title = "Todos os Chamados"

    headers = ['ID Chamado', 'Usuário', 'Data', 'Urgência', 'Status', 'Descrição']
    ws.append(headers)

    # Estilo do cabeçalho
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )

    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    # Preencher dados
    for c in chamados_todos:
        ws.append([
            c.id,
            c.usuario.username if c.usuario else 'N/A',
            c.data.strftime("%d/%m/%Y %H:%M:%S") if c.data else '',
            c.urgencia,
            c.status,
            c.descricao
        ])

    # Formatação geral das células (centralizar e aplicar bordas)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=6):
        for cell in row:
            if cell.column == 6:  # Descrição alinhada à esquerda
                cell.alignment = Alignment(horizontal="left", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border

    # Linhas alternadas (zebra striping)
    fill_gray = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        if row[0].row % 2 == 0:
            for cell in row:
                cell.fill = fill_gray

    # Cores para urgência
    urgencia_col = 4
    for row in ws.iter_rows(min_row=2, min_col=urgencia_col, max_col=urgencia_col):
        for cell in row:
            if cell.value == "Baixa":
                cell.fill = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")  # verde
            elif cell.value == "Média":
                cell.fill = PatternFill(start_color="FFA500", end_color="FFA500", fill_type="solid")  # laranja
            elif cell.value == "Alta":
                cell.fill = PatternFill(start_color="FF6347", end_color="FF6347", fill_type="solid")  # vermelho
                cell.font = Font(bold=True, color="FFFFFF")

    # Ajustar largura das colunas automaticamente
    for col in ws.columns:
        max_length = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max_length + 2

    # Exportar para download
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    nome_arquivo = "relatorio_geral.xlsx"

    return send_file(
        output,
        download_name=nome_arquivo,
        as_attachment=True,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    

# ALTERAR STATUS DE CHAMADO
@chamados_bp.route('/alterar_status', methods=['POST'])
@login_required
def alterar_status():
    if not current_user.is_admin:
        return "Acesso negado", 403

    chamado_id = int(request.form['id'])
    novo_status = request.form['status']

    chamado = Chamado.query.get(chamado_id)
    if chamado:
        chamado.status = novo_status
        db.session.commit()

    return redirect(url_for('chamados.index'))


# REMOVER NOTIFICAÇÃO (SINO)
@chamados_bp.route('/remover_notificacao', methods=['POST'])
@login_required
def remover_notificacao():
    mensagem = request.form.get('mensagem')

    if mensagem:
        lidas = notificacoes_lidas.setdefault(current_user.id, [])
        if mensagem not in lidas:
            lidas.append(mensagem)

    return '', 204

