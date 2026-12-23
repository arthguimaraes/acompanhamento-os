import sqlite3

def criar_tabela(conexao: sqlite3.Connection) -> None:
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS os (
            id_os INTEGER PRIMARY KEY,
            status_desc TEXT,
            equipamento TEXT,
            data_prazo_entrega TEXT,
            data_termino TEXT,
            obs TEXT
        )
        """)

def salvar_os(conexao: sqlite3.Connection, cartoes: list[dict]) -> None:
    with conexao:
        conexao.executemany("""
            INSERT INTO os (id_os, status_desc, equipamento, data_prazo_entrega, data_termino, obs)
            VALUES (:id_os, :status_desc, :equipamento, :data_prazo_entrega, :data_termino, :obs)
            ON CONFLICT(id_os) DO UPDATE SET
                status_desc = excluded.status_desc, 
                equipamento = excluded.equipamento, 
                data_prazo_entrega = excluded.data_prazo_entrega, 
                data_termino = excluded.data_termino, 
                obs = excluded.obs 
        """, cartoes)