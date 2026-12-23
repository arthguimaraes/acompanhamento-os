import secrets
import sqlite3

CARACTERES = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"

def gerar_codigo() -> str:
    codigo = ""
    for _ in range(4):
        codigo += secrets.choice(CARACTERES)
    return codigo

def criar_acessos(conexao: sqlite3.Connection) -> None:
    sem_acessos = conexao.execute("""
        SELECT id_os FROM os
        WHERE id_os NOT IN (SELECT id_os FROM acessos)
    """).fetchall()
    with conexao:
        for (id_os,) in sem_acessos:
            codigo = gerar_codigo() 
            token = secrets.token_urlsafe(16)
            conexao.execute(
                "INSERT INTO acessos (id_os, codigo, token) VALUES (?, ?, ?)", (id_os, codigo, token))
    
    