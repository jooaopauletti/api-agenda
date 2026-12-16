import os
from unittest.mock import patch, MagicMock

# Precisa vir ANTES do "from app import app"
os.environ['DATABASE_URL'] = 'sqlite:///:memory:'
os.environ['SECRET_KEY'] = 'chave-de-teste'
os.environ['GEMINI_API_KEY'] = 'chave-falsa'

import pytest
from app import app
from models import db


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.app_context():
        db.drop_all()
        db.create_all()
    with app.test_client() as client:
        yield client


def test_listar_sem_login(client):
    resposta = client.get('/contatos')
    assert resposta.status_code == 401


def test_cadastro_sem_senha(client):
    resposta = client.post('/cadastro', json={'login': 'joao'})
    assert resposta.status_code == 400
    assert resposta.get_json()['erro'] == 'Login e senha são obrigatórios'


def test_cadastro_ok(client):
    resposta = client.post('/cadastro', json={'login': 'joao', 'senha': '123'})
    assert resposta.status_code == 201


def test_cadastro_repetido(client):
    client.post('/cadastro', json={'login': 'joao', 'senha': '123'})             # 1º cadastro
    resposta = client.post('/cadastro', json={'login': 'joao', 'senha': '123'})  # 2º, mesmo login
    assert resposta.status_code == 409
    assert resposta.get_json()['erro'] == 'Login já existe'

def test_login_sem_senha(client):
    resposta = client.post('/login', json={'login': 'joao'})
    assert resposta.status_code == 400


def test_login_senha_errada(client):
    client.post('/cadastro', json={'login': 'joao', 'senha': '123'})
    resposta = client.post('/login', json={'login': 'joao', 'senha': 'errada'})
    assert resposta.status_code == 401
    assert resposta.get_json()['erro'] == 'Login ou senha inválidos'


def test_login_ok(client):
    client.post('/cadastro', json={'login': 'joao', 'senha': '123'})
    resposta = client.post('/login', json={'login': 'joao', 'senha': '123'})
    assert resposta.status_code == 200

def fazer_login(client):
    client.post('/cadastro', json={'login': 'joao', 'senha': '123'})
    client.post('/login', json={'login': 'joao', 'senha': '123'})


def test_adicionar_contato_sem_email(client):
    fazer_login(client)
    resposta = client.post('/contatos', json={'nome': 'Maria', 'telefone': '11 98765-4321'})
    assert resposta.status_code == 400


def test_adicionar_e_listar_contato(client):
    fazer_login(client)
    client.post('/contatos', json={'nome': 'Maria', 'telefone': '11 98765-4321', 'email': 'maria@email.com'})

    resposta = client.get('/contatos')
    contatos = resposta.get_json()

    assert resposta.status_code == 200
    assert len(contatos) == 1
    assert contatos[0]['nome'] == 'Maria'

def test_editar_contato(client):
    fazer_login(client)
    client.post('/contatos', json={'nome': 'Maria', 'telefone': '111', 'email': 'maria@email.com'})

    resposta = client.put('/contatos/1', json={'nome': 'Maria Silva', 'telefone': '222', 'email': 'nova@email.com'})

    assert resposta.status_code == 200
    assert resposta.get_json()['nome'] == 'Maria Silva'


def test_editar_contato_inexistente(client):
    fazer_login(client)
    resposta = client.put('/contatos/99', json={'nome': 'X', 'telefone': '1', 'email': 'x@email.com'})
    assert resposta.status_code == 404


def test_deletar_contato(client):
    fazer_login(client)
    client.post('/contatos', json={'nome': 'Maria', 'telefone': '111', 'email': 'maria@email.com'})

    resposta = client.delete('/contatos/1')
    assert resposta.status_code == 200

    resposta = client.get('/contatos')
    assert resposta.get_json() == []

def gemini_falso(texto_resposta):
    resposta_falsa = MagicMock()
    resposta_falsa.text = texto_resposta
    return patch('app.cliente.models.generate_content', return_value=resposta_falsa)


def test_texto_vazio(client):
    fazer_login(client)
    resposta = client.post('/contatos/texto', json={})
    assert resposta.status_code == 400


def test_texto_ok(client):
    fazer_login(client)
    with gemini_falso('{"nome": "Pedro", "telefone": "11 97777-6666", "email": "pedro@email.com"}'):
        resposta = client.post('/contatos/texto', json={'texto': 'Salva o Pedro...'})

    assert resposta.status_code == 201
    assert client.get('/contatos').get_json()[0]['nome'] == 'Pedro'


def test_texto_ia_sem_email(client):
    fazer_login(client)
    with gemini_falso('{"nome": "Pedro", "telefone": "11 97777-6666", "email": null}'):
        resposta = client.post('/contatos/texto', json={'texto': 'Salva o Pedro...'})

    assert resposta.status_code == 400

def test_texto_gemini_indisponivel(client):
    fazer_login(client)
    with patch('app.cliente.models.generate_content', side_effect=Exception('Gemini fora do ar')):
        resposta = client.post('/contatos/texto', json={'texto': 'Salva o Pedro...'})

    assert resposta.status_code == 503
    assert resposta.get_json()['erro'] == 'Serviço de IA indisponível'