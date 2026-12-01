from google import genai          # biblioteca do Gemini
from dotenv import load_dotenv    # .env leitura
import os
import json

load_dotenv()
chave = os.getenv('GEMINI_API_KEY')

cliente = genai.Client(api_key=GEMINI_API_KEY)   # conector chave API

resposta = cliente.models.generate_content(
    model='gemini-3.5-flash-lite',           # modelo AI Studio
        contents='''Extraia do texto abaixo o nome, o telefone e o e-mail.
Responda somente com um JSON contendo exatamente as chaves "nome", "telefone" e "email", sem nenhum texto antes ou depois.

Texto: Salva a Maria Souza, o telefone dela é 11 98888-7777 e o email é maria@email.com'''
)

dados = json.loads(resposta.text)   # transforma o texto em dicionário

print(dados['nome'])
print(dados['telefone'])
print(dados['email'])
