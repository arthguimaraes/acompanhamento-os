import secrets
import sqlite3
from leitor import escolher_prazo
from status import traduzir_status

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

def consultar_os(conexao: sqlite3.Connection, id_os: int, codigo: str) -> dict | None:
    busca = conexao.execute("""
        SELECT os.status_desc, os.equipamento, os.data_prazo_entrega, os.data_termino, os.ausencias
        FROM os
        JOIN acessos ON acessos.id_os = os.id_os
        WHERE acessos.id_os = ? AND acessos.codigo = ? 
""", (id_os, codigo.strip().upper())).fetchone()
    if busca is None:
        return None
    status, equipamento, data_prazo_entrega, data_termino, ausencias = busca
    prazo = escolher_prazo({
        "data_prazo_entrega": data_prazo_entrega,
        "data_termino": data_termino
    })
    return {
        "id_os": id_os,
        "status_desc": traduzir_status(status, ausencias),
        "equipamento": equipamento,
        "prazo": prazo,
    }
    