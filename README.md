# 🔗 API REST - Agenda de Contatos

API REST desenvolvida em Python com Flask e SQLAlchemy, sem interface HTML — toda comunicação é feita via JSON. Cada usuário possui login próprio e gerencia sua lista de contatos de forma independente.

## Funcionalidades
- 🔐 Cadastro e login de usuários (senha protegida com hash)
- 👤 Autenticação via sessão
- ✅ CRUD completo de contatos (criar, listar, buscar, editar, remover), vinculados ao usuário autenticado
- 🤖 Cadastro de contatos a partir de texto livre: a IA (Google Gemini) extrai nome, telefone e e-mail automaticamente
- 🐳 Pronta para rodar em container Docker

## Endpoints

| Método | Rota                  | Descrição                                   |
|--------|-----------------------|---------------------------------------------|
| POST   | `/cadastro`           | Cria um novo usuário                        |
| POST   | `/login`              | Autentica o usuário                         |
| GET    | `/contatos`           | Lista os contatos do usuário                |
| POST   | `/contatos`           | Adiciona um novo contato                    |
| POST   | `/contatos/texto`     | Adiciona um contato a partir de texto livre (IA) |
| GET    | `/contatos/<id>`      | Busca um contato específico                 |
| PUT    | `/contatos/<id>`      | Edita um contato existente                  |
| DELETE | `/contatos/<id>`      | Remove um contato                           |

### Exemplo: cadastro via texto livre
```json
POST /contatos/texto
{"texto": "Salva o Pedro Lima, telefone 11 97777-6666, email pedro@email.com"}
```

## Variáveis de ambiente
Crie um arquivo `.env` na raiz do projeto (sem aspas nos valores):

```
SECRET_KEY=sua_chave_secreta
GEMINI_API_KEY=sua_chave_do_gemini
```

## Como executar

### Opção 1: com Docker (recomendado)
Requer o [Docker](https://www.docker.com/) instalado.

```bash
docker build -t api-agenda .
docker run -p 5000:5000 --env-file .env api-agenda
```

A API fica disponível em `http://localhost:5000`.

> O banco SQLite é criado vazio dentro do container e é apagado junto com ele.

### Opção 2: localmente
1. Clone o repositório
2. Crie um ambiente virtual e instale as dependências
3. Crie o arquivo `.env` (veja acima)
4. Execute o arquivo `app.py`

```bash
pip install -r requirements.txt
python app.py
```

## Testando a API
Recomendado usar o [Postman](https://www.postman.com/) para testar os endpoints, já que não há interface visual.

## Tecnologias
- Python 3.12
- Flask
- SQLAlchemy (ORM)
- SQLite
- Werkzeug (hash de senha)
- Google Gemini API (IA generativa)
- Docker

## Autor
João Pauletti