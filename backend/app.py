from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from pymongo import MongoClient
from bson.objectid import ObjectId
import os

app = Flask(__name__)
CORS(app)

frontend_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'frontend')

mongo_uri = os.getenv('MONGO_URI', 'mongodb://mongo:27017')
client = MongoClient(mongo_uri)
db = client['ong_db']
collection = db['projetos']


def formato_projeto(projeto):
    return {
        'id': str(projeto['_id']),
        'tema': projeto.get('tema', ''),
        'nome': projeto.get('nome', ''),
        'descricao': projeto.get('descricao', ''),
        'status': projeto.get('status', ''),
        'beneficiarios': projeto.get('beneficiarios', 0),
        'parceiros': projeto.get('parceiros', ''),
        'estado': projeto.get('estado', ''),
        'endereco': projeto.get('endereco', ''),
        'numero': projeto.get('numero', ''),
        'complemento': projeto.get('complemento', ''),
        'cep': projeto.get('cep', ''),
        'data_inicio': projeto.get('data_inicio', ''),
        'data_fim': projeto.get('data_fim', ''),
        'horario_inicio': projeto.get('horario_inicio', ''),
        'horario_fim': projeto.get('horario_fim', '')
    }


@app.route('/projetos', methods=['GET'])
def listar():
    projetos = [formato_projeto(p) for p in collection.find()]
    return jsonify(projetos)


@app.route('/projetos', methods=['POST'])
def criar():
    dados = request.json or {}
    nome = dados.get('nome', '').strip()
    descricao = dados.get('descricao', '').strip()
    status = dados.get('status', '').strip()
    tema = dados.get('tema', '').strip()
    parceiros = dados.get('parceiros', '').strip()
    beneficiarios = dados.get('beneficiarios')
    data_inicio = dados.get('data_inicio', '').strip()
    data_fim = dados.get('data_fim', '').strip()
    horario_inicio = dados.get('horario_inicio', '').strip()
    horario_fim = dados.get('horario_fim', '').strip()
    estado = dados.get('estado', '').strip()
    endereco = dados.get('endereco', '').strip()
    numero = dados.get('numero', '').strip()
    complemento = dados.get('complemento', '').strip()
    cep = dados.get('cep', '').strip()

    try:
        beneficiarios = int(beneficiarios) if beneficiarios is not None and beneficiarios != '' else None
    except (ValueError, TypeError):
        beneficiarios = None

    if not tema or not nome or not descricao or not status or not parceiros or beneficiarios is None:
        return jsonify({'erro': 'tema, nome, descricao, status, parceiros e beneficiarios são obrigatórios'}), 400

    if beneficiarios <= 0:
        return jsonify({'erro': 'beneficiarios deve ser um número inteiro positivo'}), 400

    if status == 'Agendado' and (not data_inicio or not data_fim or not horario_inicio or not horario_fim):
        return jsonify({'erro': 'data_inicio, data_fim, horario_inicio e horario_fim são obrigatórios para status Agendado'}), 400

    if status == 'Agendado' and data_inicio == data_fim and horario_inicio >= horario_fim:
        return jsonify({'erro': 'horario_fim deve ser maior que horario_inicio quando data_inicio é igual a data_fim'}), 400

    projeto_data = {
        'tema': tema,
        'nome': nome,
        'descricao': descricao,
        'status': status,
        'parceiros': parceiros,
        'beneficiarios': beneficiarios
    }
    # adicionar localização, mesmo que vazia
    projeto_data['estado'] = estado
    projeto_data['endereco'] = endereco
    projeto_data['numero'] = numero
    projeto_data['complemento'] = complemento
    projeto_data['cep'] = cep
    if status == 'Agendado':
        projeto_data['data_inicio'] = data_inicio
        projeto_data['data_fim'] = data_fim
        projeto_data['horario_inicio'] = horario_inicio
        projeto_data['horario_fim'] = horario_fim
    else:
        projeto_data['data_inicio'] = data_inicio
        projeto_data['data_fim'] = data_fim
        projeto_data['horario_inicio'] = horario_inicio
        projeto_data['horario_fim'] = horario_fim

    resultado = collection.insert_one(projeto_data)
    projeto = collection.find_one({'_id': resultado.inserted_id})
    return jsonify(formato_projeto(projeto)), 201


@app.route('/projetos/<id>', methods=['GET'])
def obter(id):
    try:
        projeto = collection.find_one({'_id': ObjectId(id)})
    except Exception:
        return jsonify({'erro': 'ID inválido'}), 400

    if not projeto:
        return jsonify({'erro': 'Projeto não encontrado'}), 404

    return jsonify(formato_projeto(projeto))


@app.route('/projetos/<id>', methods=['PUT'])
def atualizar(id):
    dados = request.json or {}
    atualizacoes = {}

    if 'nome' in dados:
        atualizacoes['nome'] = dados['nome'].strip()
    if 'descricao' in dados:
        atualizacoes['descricao'] = dados['descricao'].strip()
    if 'status' in dados:
        atualizacoes['status'] = dados['status'].strip()
    if 'tema' in dados:
        atualizacoes['tema'] = dados['tema'].strip()
    if 'parceiros' in dados:
        atualizacoes['parceiros'] = dados['parceiros'].strip()
    if 'beneficiarios' in dados:
        try:
            atualizacoes['beneficiarios'] = int(dados['beneficiarios'])
            if atualizacoes['beneficiarios'] <= 0:
                return jsonify({'erro': 'beneficiarios deve ser um número inteiro positivo'}), 400
        except (ValueError, TypeError):
            return jsonify({'erro': 'beneficiarios deve ser um número inteiro positivo'}), 400
    if 'data_inicio' in dados:
        atualizacoes['data_inicio'] = dados['data_inicio'].strip()
    if 'data_fim' in dados:
        atualizacoes['data_fim'] = dados['data_fim'].strip()
    if 'horario_inicio' in dados:
        atualizacoes['horario_inicio'] = dados['horario_inicio'].strip()
    if 'horario_fim' in dados:
        atualizacoes['horario_fim'] = dados['horario_fim'].strip()
    if 'estado' in dados:
        atualizacoes['estado'] = dados['estado'].strip()
    if 'endereco' in dados:
        atualizacoes['endereco'] = dados['endereco'].strip()
    if 'numero' in dados:
        atualizacoes['numero'] = dados['numero'].strip()
    if 'complemento' in dados:
        atualizacoes['complemento'] = dados['complemento'].strip()
    if 'cep' in dados:
        atualizacoes['cep'] = dados['cep'].strip()

    if ('status' in dados and dados['status'].strip() == 'Agendado') or ('data_inicio' in dados or 'data_fim' in dados or 'horario_inicio' in dados or 'horario_fim' in dados):
        if dados.get('status', '').strip() == 'Agendado':
            if not dados.get('data_inicio') or not dados.get('data_fim') or not dados.get('horario_inicio') or not dados.get('horario_fim'):
                return jsonify({'erro': 'data_inicio, data_fim, horario_inicio e horario_fim são obrigatórios para status Agendado'}), 400
            if dados.get('data_inicio') == dados.get('data_fim') and dados.get('horario_inicio') >= dados.get('horario_fim'):
                return jsonify({'erro': 'horario_fim deve ser maior que horario_inicio quando data_inicio é igual a data_fim'}), 400

    if not atualizacoes:
        return jsonify({'erro': 'Nenhum campo para atualizar'}), 400

    try:
        resultado = collection.update_one({'_id': ObjectId(id)}, {'$set': atualizacoes})
    except Exception:
        return jsonify({'erro': 'ID inválido'}), 400

    if resultado.matched_count == 0:
        return jsonify({'erro': 'Projeto não encontrado'}), 404

    projeto = collection.find_one({'_id': ObjectId(id)})
    return jsonify(formato_projeto(projeto))


@app.route('/projetos/<id>', methods=['DELETE'])
def deletar(id):
    try:
        resultado = collection.delete_one({'_id': ObjectId(id)})
    except Exception:
        return jsonify({'erro': 'ID inválido'}), 400

    if resultado.deleted_count == 0:
        return jsonify({'erro': 'Projeto não encontrado'}), 404

    return jsonify({'msg': 'removido'})


@app.route('/')
def index():
    return send_from_directory(frontend_dir, 'index.html')


@app.route('/<path:filename>')
def frontend_files(filename):
    return send_from_directory(frontend_dir, filename)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
