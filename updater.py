from datetime import datetime
import time
import sqlite3
from leitor import ler_quadro
from acessos import criar_acessos
from banco import criar_tabela, salvar_os

URL_QUADRO = "http://192.168.1.200/quadro/"
INTERVALO = 300

def atualizar(conexao: sqlite3.Connection) -> None:
    leitura = ler_quadro(URL_QUADRO)
    hora = datetime.now().strftime("%H:%M:%S")
    if leitura is None:
        print(f"A leitura falhou {hora}")
        return
    salvar_os(conexao, leitura)
    criar_acessos(conexao)
    print(f'Sucesso! {hora} - {len(leitura)} ordens de serviço.')

if __name__ == "__main__":
    conexao = sqlite3.connect('dados.db')
    criar_tabela(conexao)
    while True:
        atualizar(conexao)
        time.sleep(INTERVALO)