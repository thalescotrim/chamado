# blueprints/api.py

from flask import Blueprint, jsonify, request
from datetime import datetime
from models import Chamado, Usuario
from database import db

api_bp = Blueprint('api', __name__)
API_TOKEN = 'seu-token-aqui'  # Idealmente usar variáveis de ambiente

def verificar_token(req):
    token = req.headers.get('Authorization')
    return token == f"Bearer {API_TOKEN}"

@api_bp.route('/api/chamados', methods=['GET'])
def api_listar_chamados():
    if not verificar_token(request):
        return jsonify({'erro': 'Não autorizado'}), 401

    chamados = Chamado.query.all()
    lista = []
    for c in chamados:
        lista.append({
            'id': c.id,
            'usuario_id': c.usuario_id,
            'data': c.data.strftime('%Y-%m-%d %H:%M:%S'),
            'urgencia': c.urgencia,
            'descricao': c.descricao,
            'status': c.status
        })
    return jsonify(lista), 200

@api_bp.route('/api/chamados', methods=['POST'])
def api_criar_chamado():
    if not verificar_token(request):
        return jsonify({'erro': 'Não autorizado'}), 401

    data = request.get_json()
    chamado = Chamado(
        usuario_id=data['usuario_id'],
        data=datetime.now(),
        urgencia=data['urgencia'],
        descricao=data['descricao'],
        status='Pendente'
    )
    db.session.add(chamado)
    db.session.commit()

    return jsonify({'mensagem': 'Chamado criado com sucesso!', 'id': chamado.id}), 201
