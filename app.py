from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
import sqlite3
from acessos import consultar_os

BANCO = "teste.db"

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.get("/")
def pagina_consulta(request: Request):
    return templates.TemplateResponse(request, "consulta.html")

@app.post("/consulta")
def consulta(request: Request, id_os: int = Form(), codigo: str = Form()):
    conexao = sqlite3.connect(BANCO)
    ordem = consultar_os(conexao, id_os, codigo)
    conexao.close()
    if ordem is None:
        return templates.TemplateResponse(request, "consulta.html", {"erro": "Número da OS ou código incorreto."})
    return templates.TemplateResponse(request, "ordem.html", {"ordem": ordem})