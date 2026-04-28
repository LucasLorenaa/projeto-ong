from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from bson.objectid import ObjectId
import os

app = Flask(__name__)
CORS(app)

mongo_uri = os.getenv('MONGO_URI', 'mongodb://mongo:27017')
client = MongoClient(mongo_uri)
db = client['ong_db']
collection = db['projetos']

@app.route('/projetos', methods=['GET'])
def listar():
    return jsonify([
        {'id': str(p['_id']), 'nome': p['nome'], 'descricao': p['descricao'], 'status': p['status']}
        for p in collection.find()
    ])

@app.route('/projetos', methods=['POST'])
def criar():
    collection.insert_one(request.json)
    return {'msg': 'ok'}, 201

@app.route('/projetos/<id>', methods=['DELETE'])
def deletar(id):
    collection.delete_one({'_id': ObjectId(id)})
    return {'msg': 'removido'}

app.run(host='0.0.0.0', port=5000, debug=True)
