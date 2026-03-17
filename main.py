# API de livros

# GET, POST, PUT, DELETE

# Get - Buscar os dados dos livros(CREATE)
# Post - Adicionar novos livros(Read)
# Put - Atualizar informações dos livros(Update)
# Delete - Deletar informações dos livros(Delete)

# CRUD

# Create
# Read
# Update
# Delete

# vamos acessar nosso Endpoint
# E vamos acessar os PATH's do nosso Endpoint

# Path ou Rota
# Query Strings

# 200 300 400 500

# Documentação Swagger -> Documentar os endpoints da nossa aplicação (da nossa API)

# Olha, acessa minha documentação swagger nesse endpoint -> http://endpointdelivros/docs/

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from typing import Optional
import secrets
import os


from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


app = FastAPI(
    title="API de Livros",
    description="API para gerenciamento de livros",
    version="1.0.0",
    contact={ 
        "name":"Afranio Spohr",
        "email":"afraniorogerio@gmail.com"
        }
)

# variveis de ambiente
MEU_USUARIO = os.getenv("meu_usuario")
MINHA_SENHA = os.getenv("minha_senha")

security = HTTPBasic()

livros = []

meus_livrozinhos = {}

class Livro(BaseModel):
    nome_livro: str
    autor_livro: str
    ano_livro: int

def autenticar_meu_usuario(credentials: HTTPBasicCredentials = Depends(security)):
    is_username_correct = secrets.compare_digest(credentials.username, MEU_USUARIO)
    is_password_correct = secrets.compare_digest(credentials.password, MINHA_SENHA)
    if not (is_username_correct and is_password_correct):
        raise HTTPException(
            status_code=401,
            detail="Usuário ou senha incorretos",
            headers={"WWW-Authenticate": "Basic"}
        )
    
 
@app.get("/")
def hello_world():
    return {"Hello": " World!"}

@app.get("/Livros")
def get_livros(page: int = 1, limit: int = 10, credentials: HTTPBasicCredentials = Depends(autenticar_meu_usuario)):
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="Page ou limit estão com valores inválidos!!!")
    
    if not meus_livrozinhos:
        return {"message": "Não existe nenhum livro!!"}
    
    livros_ordenados = sorted(meus_livrozinhos.items(), key=lambda x: x[0])
    start = (page - 1) * limit
    end = start + limit
    
    paginated_books = [
        {
            "id": id_livro,
            "nome_livro": livro_data["nome_livro"],
            "autor_livro": livro_data["autor_livro"],
            "ano_livro": livro_data["ano_livro"]
        }
        for id_livro, livro_data in livros_ordenados[start:end]
    ]
    
    return {
        "page": page,
        "limit": limit,
        "total": len(meus_livrozinhos),
        "livros": paginated_books
    }

# id do livro
# nome do livro
# autor do livro
# ano de lançamento do livro
@app.post("/adiciona")
def post_livros(id_livro: int, livro: Livro, credentials: HTTPBasicCredentials = Depends(autenticar_meu_usuario)):
    if id_livro in meus_livrozinhos:
        raise HTTPException(status_code=400, detail="Esse livro já existe!")
    else:
        meus_livrozinhos[id_livro] = livro.dict()
        return {"message": "O livro foi criado com sucesso!"}
    
# Dicionario = HashMap
# Chave -> Valor
   
@app.put("/atualiza/{id_livro}")
def put_livros(id_livro: int, livro: Livro, credentials: HTTPBasicCredentials = Depends(autenticar_meu_usuario)):
    meu_livro = meus_livrozinhos.get(id_livro)
    if not meu_livro:
        raise HTTPException(status_code=404, detail="Esse livro nao foi encontrado!")
    else:
        # eu jogo essa informação dentro do meu antigo dicionário (o que é meus_livrozinhos)
        # e Nãooo dentro da REFERENCIA do antigo dicionario
        # Antigo dicionario != Referencia do antigo dicionario
        meus_livrozinhos [id_livro] = livro.dict()
        return {"message": "As informações do seu livro foram atualizadas com sucesso!"}
    
@app.delete("/deletar/{id_livro}")
def delete_livros(id_livro: int, credentials: HTTPBasicCredentials = Depends(autenticar_meu_usuario)):
    if id_livro not in meus_livrozinhos:
        raise HTTPException(status_code=404, detail="Esse livro nao foi encontrado!")
    else:
        del meus_livrozinhos[id_livro]
        return {"message": "O livro foi deletado com sucesso!"}
    
# ACID
    