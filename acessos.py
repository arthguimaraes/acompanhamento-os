import secrets
import sqlite3
from leitor import escolher_prazo
from status import traduzir_status
import time

CARACTERES = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
MAX_ERROS = 5
TEMPO_BLOQUEIO = 15 * 60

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

def registrar_erro(conexao: sqlite3.Connection, id_os: int) -> None:
    with conexao:
        conexao.execute("""
            INSERT INTO tentativas (id_os, erros, ultimo_erro)
            VALUES (?, 1, ?)
            ON CONFLICT(id_os) DO UPDATE SET
                erros = erros + 1,
                ultimo_erro = excluded.ultimo_erro
""", (id_os, time.time()))

def limpar_erros(conexao: sqlite3.Connection, id_os: int) -> None:
    with conexao:
        conexao.execute("""
            DELETE FROM tentativas
            WHERE id_os = ?
""", (id_os,))

def esta_bloqueada(conexao: sqlite3.Connection, id_os: int) -> bool:
    busca = conexao.execute("""
        SELECT erros, ultimo_erro FROM tentativas
        WHERE id_os = ?
""", (id_os,)).fetchone()
    if busca is None:
        return False
    erros, ultimo_erro = busca
    if time.time() - ultimo_erro >= TEMPO_BLOQUEIO:
        limpar_erros(conexao, id_os)
        return False
    return erros >= MAX_ERROS
    
    