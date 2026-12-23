import sqlite3

def criar_tabela(conexao: sqlite3.Connection) -> None:
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS os (
            id_os INTEGER PRIMARY KEY,
            status_desc TEXT,
            equipamento TEXT,
            data_prazo_entrega TEXT,
            data_termino TEXT,
            obs TEXT,
            ausencias INTEGER NOT NULL DEFAULT 0
        )
        """)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS acessos (
            id_os INTEGER PRIMARY KEY,
            codigo TEXT NOT NULL,
            token TEXT NOT NULL UNIQUE
    )   
    """)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS tentativas (
            id_os INTEGER PRIMARY KEY,
            erros INTEGER NOT NULL,
            ultimo_erro REAL NOT NULL
        )
    """)

def salvar_os(conexao: sqlite3.Connection, cartoes: list[dict]) -> None:
    if not cartoes:
        return
    with conexao:
        conexao.execute("UPDATE os SET ausencias = ausencias + 1")
        conexao.executemany("""
            INSERT INTO os (id_os, status_desc, equipamento, data_prazo_entrega, data_termino, obs)
            VALUES (:id_os, :status_desc, :equipamento, :data_prazo_entrega, :data_termino, :obs)
            ON CONFLICT(id_os) DO UPDATE SET
                status_desc = excluded.status_desc, 
                equipamento = excluded.equipamento, 
                data_prazo_entrega = excluded.data_prazo_entrega, 
                data_termino = excluded.data_termino, 
                obs = excluded.obs,
                ausencias = 0
        """, cartoes)

