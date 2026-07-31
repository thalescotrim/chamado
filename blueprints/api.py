import os
from datetime import datetime

from flask import Blueprint, jsonify, request

from database import db
from models import Chamado, Usuario

api_bp = Blueprint('api', __name__)


def verificar_token(req):
    api_token = os.getenv('API_TOKEN')
    return bool(api_token) and req.headers.get('Authorization') == f'Bearer {api_token}'


@api_bp.route('/api/chamados', methods=['GET'])
def api_listar_chamados():
    if not verificar_token(request):
        return jsonify({'erro': 'Não autorizado'}), 401

    chamados = Chamado.query.order_by(Chamado.data.desc()).all()
    return jsonify([
        {
            'id': chamado.id,
            'usuario_id': chamado.usuario_id,
            'data': chamado.data.isoformat() if chamado.data else None,
            'urgencia': chamado.urgencia,
            'descricao': chamado.descricao,
            'status': chamado.status,
        }
        for chamado in chamados
    ])


@api_bp.route('/api/chamados', methods=['POST'])
def api_criar_chamado():
    if not verificar_token(request):
        return jsonify({'erro': 'Não autorizado'}), 401

    data = request.get_json(silent=True) or {}
    required = {'usuario_id', 'urgencia', 'descricao'}
    if not required.issubset(data):
        return jsonify({'erro': 'Campos obrigatórios ausentes'}), 400
    if not db.session.get(Usuario, data['usuario_id']):
        return jsonify({'erro': 'Usuário não encontrado'}), 404

    chamado = Chamado(
        usuario_id=data['usuario_id'],
        data=datetime.now(),
        urgencia=data['urgencia'],
        descricao=data['descricao'].strip(),
        status='Pendente',
    )
    db.session.add(chamado)
    db.session.commit()
    return jsonify({'mensagem': 'Chamado criado com sucesso', 'id': chamado.id}), 201
