import json
import requests
from bs4 import BeautifulSoup

CAMPOS_PERMITIDOS = ['id_os', 'status_desc', 'equipamento', 'data_prazo_entrega', 'data_termino', 'obs']
DATAS_VAZIAS = ["", "0000-00-00", None]

def baixar_pagina(url: str) -> str | None:
    try:
        resposta = requests.get(url, timeout=10)
        resposta.raise_for_status()
        return resposta.text
    except requests.RequestException as erro:
        print("Falha ao baixar: ", erro)
        return None

def ler_quadro(url: str) -> list[dict] | None:
    html = baixar_pagina(url)
    if html is None:
        return None
    try:
        cartoes = ler_cartoes(html)
    except(KeyError, json.JSONDecodeError) as erro:
        print('Falha ao ler os cartões: ', erro)
        return None
    if not cartoes:
        return None
    return cartoes

def filtrar_campos(cartao: dict) -> dict:
    limpo = {}
    for campo in CAMPOS_PERMITIDOS:
        if campo in cartao:
            limpo[campo] = cartao[campo]
    return limpo

def ler_cartoes(html: str) -> list[dict]: 
    sopa = BeautifulSoup(html, "html.parser")
    cartoes = []
    for tag in sopa.select(".card-clickable"):
        texto = tag['data-os']
        dados = json.loads(texto)
        cartoes.append(filtrar_campos(dados))
    return cartoes

def escolher_prazo(cartao: dict) -> str | None:
    data_entrega = cartao.get("data_prazo_entrega")
    if data_entrega not in DATAS_VAZIAS:
        return data_entrega
    prazo_termino = cartao.get("data_termino")
    if prazo_termino not in DATAS_VAZIAS:
        return prazo_termino
    return None


            