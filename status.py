STATUS_CLIENTE = {
    "01 ESPERA": "Recebido, na fila",
    "02 EM ANDAMENTO": "Em manutenção.",
    "03 AGUARDANDO CLIENTE APROVAR": "Orçamento pronto, fale com a loja",
    "04 ORÇAMENTO APROVADO": "Aprovado, serviço em andamento"
}

def traduzir_status(status_desc: str, ausencias: int) -> str:
    if ausencias >= 2:
        return "Serviço finalizado, fale com a loja."
    else:
        return STATUS_CLIENTE.get(status_desc, "Em atendimento, fale com a loja")
    
