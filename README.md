# 🔗 API REST - Agenda de Contatos

API REST desenvolvida em Python com Flask e SQLAlchemy, sem interface HTML — toda comunicação é feita via JSON. Cada usuário possui login próprio e gerencia sua lista de contatos de forma independente.

🌐 **API no ar:** https://api-agenda-lms5.onrender.com

> Hospedada no plano gratuito do Render: após 15 minutos sem uso a API "hiberna", e a primeira requisição pode levar cerca de 1 minuto. O banco de dados é reiniciado periodicamente, então os dados de teste não são permanentes.

## Funcionalidades
- 🔐 Cadastro e login de usuários (senha protegida com hash)
- 👤 Autenticação via sessão
- ✅ CRUD completo de contatos (criar, listar, buscar, editar, remover), vinculados ao usuário autenticado
- 🤖 Cadastro de contatos a partir de texto livre: a IA (Google Gemini) extrai nome, telefone e e-mail automaticamente
- 🛡️ Validação de dados: campos obrigatórios, login duplicado, falhas da IA e respostas de erro padronizadas
- 🧪 Testes automatizados com pytest, incluindo mock da API do Gemini
- 🐳 Containerizada com Docker e servida com Gunicorn
- 🚀 Deploy contínuo no Render a cada push na branch `main`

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

### Códigos de resposta

| Código | Significado                                      |
|--------|--------------------------------------------------|
| 200    | Sucesso                                          |
| 201    | Recurso criado                                   |
| 400    | Campos obrigatórios ausentes ou vazios           |
| 401    | Não autenticado ou login/senha inválidos         |
| 404    | Contato não encontrado                           |
| 409    | Login já existe                                  |
| 503    | Serviço de IA indisponível                       |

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
docker run --rm -p 5000:5000 --env-file .env api-agenda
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

## Testes
Os 16 testes usam um banco em memória e simulam as respostas do Gemini (mock), inclusive falhas da IA, então não alteram seus dados nem consomem a API.

```bash
pytest
```

## Testando manualmente
Recomendado usar o [Postman](https://www.postman.com/) para testar os endpoints, já que não há interface visual. Use a URL da API no ar ou `http://localhost:5000`.

## Tecnologias
- Python 3.12
- Flask
- SQLAlchemy (ORM)
- SQLite
- Werkzeug (hash de senha)
- Google Gemini API (IA generativa)
- pytest + unittest.mock
- Docker
- Gunicorn
- Render (deploy)

## Autor
João Pauletti