from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
import sqlite3
from acessos import consultar_os, esta_bloqueada, registrar_erro, limpar_erros
from fastapi.staticfiles import StaticFiles

BANCO = "teste.db"

app = FastAPI()
templates = Jinja2Templates(directory="templates")

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def pagina_consulta(request: Request):
    return templates.TemplateResponse(request, "consulta.html")

@app.post("/consulta")
def consulta(request: Request, id_os: int = Form(), codigo: str = Form()):
    conexao = sqlite3.connect(BANCO)
    if esta_bloqueada(conexao, id_os):
        conexao.close()
        return templates.TemplateResponse(request, "consulta.html", {"erro": "Muitas tentativas. Tente de novo em 15 minutos."})
    ordem = consultar_os(conexao, id_os, codigo)
    if ordem is None:
        registrar_erro(conexao, id_os)
        conexao.close()
        return templates.TemplateResponse(request, "consulta.html", {"erro": "Número da OS ou código incorreto."})
    else:
        limpar_erros(conexao, id_os)
        conexao.close()
    return templates.TemplateResponse(request, "ordem.html", {"ordem": ordem})