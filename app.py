from flask import Flask, jsonify, request, session
from models import db, Contato, Usuario
from dotenv import load_dotenv
from google import genai          # biblioteca do Gemini
import os
import json
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()
SECRET_KEY = os.getenv('SECRET_KEY')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
cliente = genai.Client(api_key=GEMINI_API_KEY)

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///apiagenda.db')

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
db.init_app(app)

with app.app_context():
    db.create_all()


@app.route('/contatos', methods=['GET'])
def listar_contatos():
    if 'usuario_id' not in session:
        return jsonify({'erro': 'não autenticado'}), 401

    contatos = Contato.query.filter_by(usuario_id=session['usuario_id']).all()

    lista = []
    for contato in contatos:
        lista.append({
            'id': contato.id,
            'nome': contato.nome,
            'telefone': contato.telefone,
            'email': contato.email
        })

    return jsonify(lista)


@app.route('/login', methods=['POST'])
def login():
    dados = request.get_json()
    login = dados.get('login', '').strip()
    senha = dados.get('senha', '').strip()

    if not login or not senha:
        return jsonify({'erro': 'Login e senha são obrigatórios'}), 400

    usuario = Usuario.query.filter_by(login=login).first()

    if usuario and check_password_hash(usuario.senha, senha):
        session['usuario_id'] = usuario.id
        return jsonify({'mensagem': 'Login realizado com sucesso!'}), 200

    return jsonify({'erro': 'Login ou senha inválidos'}), 401


@app.route('/cadastro', methods=['POST'])
def cadastro():
    dados = request.get_json()
    login = dados.get('login', '').strip() 
    senha = dados.get('senha', '').strip()

    if not login or not senha:
        return jsonify({'erro': 'Login e senha são obrigatórios'}), 400
    
    usuario_existente = Usuario.query.filter_by(login=login).first()
    if usuario_existente:
        return jsonify({'erro': 'Login já existe'}), 409

    senha_hash = generate_password_hash(senha)
    novo_usuario = Usuario(login=login, senha=senha_hash)

    db.session.add(novo_usuario)
    db.session.commit()

    return jsonify({'mensagem': 'Cadastro realizado com sucesso!'}), 201


@app.route('/contatos', methods=['POST'])
def adicionar():
    if 'usuario_id' not in session:
        return jsonify({'erro': 'não autenticado'}), 401

    dados = request.get_json()
    nome = dados.get('nome', '').strip()
    telefone = dados.get('telefone', '').strip()
    email = dados.get('email', '').strip()

    if not nome or not telefone or not email:
        return jsonify({'erro': 'Nome, telefone e email são obrigatórios'}), 400

    novo_contato = Contato(nome=nome, email=email, telefone=telefone, usuario_id=session['usuario_id'])

    db.session.add(novo_contato) 
    db.session.commit()

    return jsonify({'mensagem': 'Contato adicionado com sucesso!'}), 201


@app.route('/contatos/<int:id>', methods=['GET'])
def buscar_contato(id):
    if 'usuario_id' not in session:
        return jsonify({'erro': 'não autenticado'}), 401

    contato = Contato.query.filter_by(id=id, usuario_id=session['usuario_id']).first()

    if contato is None:
        return jsonify({'erro': 'Contato não localizado!'}), 404

    return jsonify({'id': contato.id, 'nome': contato.nome, 'telefone': contato.telefone, 'email': contato.email}), 200


@app.route('/contatos/<int:id>', methods=['PUT'])
def editar(id):
    if 'usuario_id' not in session:
        return jsonify({'erro': 'não autenticado'}), 401

    contato = Contato.query.filter_by(id=id, usuario_id=session['usuario_id']).first()

    if contato is None:
        return jsonify({'erro': 'Contato não localizado!'}), 404

    dados = request.get_json()
    nome = dados.get('nome', '').strip()
    telefone = dados.get('telefone', '').strip()
    email = dados.get('email', '').strip()

    if not nome or not telefone or not email:
        return jsonify({'erro': 'Nome, telefone e email são obrigatórios'}), 400

    contato.nome = nome
    contato.telefone = telefone
    contato.email = email
    db.session.commit()

    return jsonify({'id': contato.id, 'nome': contato.nome, 'telefone': contato.telefone, 'email': contato.email}), 200


@app.route('/contatos/<int:id>', methods=['DELETE'])
def deletar(id):
    if 'usuario_id' not in session:
        return jsonify({'erro': 'não autenticado'}), 401

    contato = Contato.query.filter_by(id=id, usuario_id=session['usuario_id']).first()

    if contato is None:
        return jsonify({'erro': 'Contato não localizado!'}), 404
    
    db.session.delete(contato)
    db.session.commit()
    return jsonify({'mensagem': 'Contato removido com sucesso!'}), 200

@app.route('/contatos/texto', methods=['POST'])
def adicionartexto():
    if 'usuario_id' not in session:
        return jsonify({'erro': 'não autenticado'}), 401

    requisicao = request.get_json()                       # lê o JSON que chegou na rota
    texto = requisicao.get('texto', '').strip()           # pega o campo "texto"

    if not texto:
        return jsonify({'erro': 'Texto é obrigatório'}), 400

    try:
        resposta = cliente.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=f'''Extraia do texto abaixo o nome, o telefone e o e-mail.
    Responda somente com um JSON contendo exatamente as chaves "nome", "telefone" e "email", sem nenhum texto antes ou depois.

    Texto: {texto}'''                                          # f-string encaixa o texto recebido
        )

        dados = json.loads(resposta.text)                     # resposta do Gemini → dicionário
    except Exception:
        return jsonify({'erro': 'Serviço de IA indisponível'}), 503

    nome = (dados.get('nome') or '').strip()              # cobre campo ausente ou null
    telefone = (dados.get('telefone') or '').strip()
    email = (dados.get('email') or '').strip()

    if not nome or not telefone or not email:
        return jsonify({'erro': 'Não foi possível identificar nome, telefone e email no texto'}), 400

    novo_contato = Contato(nome=nome, email=email, telefone=telefone, usuario_id=session['usuario_id'])

    db.session.add(novo_contato)
    db.session.commit()

    return jsonify({'mensagem': 'Contato adicionado com sucesso!'}), 201

if __name__ == '__main__':
    app.run(debug=True)