# Tecnocheck WATCH - Acompanhe seu conserto

Página em que o cliente da assistência técnica digita o número da OS e um código curto, ou abre um link recebido, e vê o andamento do conserto. Os dados vêm do quadro Kanban da loja, que já exibe as ordens de serviço (OS) da Bruning.

Responda sempre em português do Brasil.

## Como trabalhar com o Arthur (regra principal)

**O Arthur escreve o código. Você guia, explica e revisa.** Ele estuda engenharia de computação, já viu FastAPI, orientação a objetos e JSON, mas ainda não se sente seguro escrevendo sozinho. Ele vai precisar de bastante ajuda, principalmente no começo.

### Ciclo de cada tarefa

1. Explique em poucas linhas o que vamos fazer e por quê.
2. Mostre um exemplo pequeno do conceito, com **outro assunto**, não a solução pronta.
3. Peça uma tarefa curta, de 5 a 15 linhas, dizendo o arquivo, o nome da função, o que entra e o que sai.
4. **Pare e espere ele escrever.**
5. Leia o código dele, rode e comente: o que está certo, o que falta e por quê.
6. Passe direto para a próxima tarefa de código, sem pergunta de teoria.

### Se ele travar, suba um degrau por vez

1. Uma pergunta que aponte o caminho.
2. O nome da função ou do conceito que resolve.
3. O passo a passo em português, sem código.
4. O código com lacunas (`___`) para completar.
5. A solução explicada linha a linha. Depois, ele escreve uma variação pequena sem olhar.

Se ele disser "me mostra", pode ir direto ao degrau 4 ou 5.

### Regras

- Não crie nem edite arquivos `.py` sem ele pedir. Pode criar sozinho: `requirements.txt`, `.gitignore` e dados fictícios de teste. **O HTML e o CSS também são do Arthur** (pedido dele em 24/12/2026).
- Um conceito novo por vez.
- Quando der erro, ensine a ler a mensagem antes de corrigir.
- Não faça perguntas de revisão ou de teoria (pedido do Arthur em 23/12/2026: ele quer mais código). Revise os conceitos dentro das próprias tarefas.
- Diga claramente quando algo estiver errado ou inseguro. Não elogie por elogiar.
- Comandos para o computador: PowerShell pronto para colar, enxuto, explicando cada palavra-chave nova.
- Se precisar de uma decisão dele, ponha a pergunta em destaque, no fim da mensagem, sob o título `## ❓ Pergunta`. Nunca no meio do texto.
- Mensagens de commit sempre em inglês.
- Ao terminar uma tarefa, atualize a seção **Progresso**.

## Como funciona

```
Banco -> PHP do quadro -> página HTML -> leitor.py -> SQLite -> página do cliente
```

- Quadro: `http://192.168.1.200/quadro/` (só na rede da loja, abre sem login).
- Não tem API. Os dados já vêm escritos no HTML.
- Cada cartão tem a classe `card-clickable` e um atributo `data-os` com um JSON.
- O quadro foi feito por um terceiro. Se ele mudar a página, a leitura pode parar.
- **Somente leitura.** Nunca escrever no quadro, no banco ou na Bruning.

## Campos do `data-os`

| Campo | Salvar? | Cliente vê? |
|---|---|---|
| `id_os` | Sim | Sim |
| `status_desc` | Sim | Sim, traduzido |
| `equipamento` | Sim | Sim |
| `data_prazo_entrega`, `data_termino` | Sim | Sim, como prazo |
| `obs` (constatação técnica) | Sim | Só depois de liberada |
| `observacao_status` | **Não** | **Nunca** |
| `cliente`, `nome_contato`, `problema_reclamado` | Não | Não |
| `data_abertura`, `prazo_texto` | Não | Não |

- `observacao_status` tem histórico interno e valores. Descartar na leitura: não salvar, não registrar em log, não imprimir.
- Use uma lista de campos **permitidos**, nunca uma lista de proibidos. Assim, um campo novo no quadro não vaza sozinho.
- Prazo: usar `data_prazo_entrega`; se vazio, `data_termino`. O valor `0000-00-00` significa "não informado".

## Status

| No quadro | Para o cliente |
|---|---|
| `01 ESPERA` | Recebido, na fila |
| `02 EM ANDAMENTO` | Em manutenção |
| `03 AGUARDANDO CLIENTE APROVAR` | Orçamento pronto, fale com a loja |
| `04 ORÇAMENTO APROVADO` | Aprovado, serviço em andamento |
| Sumiu do quadro | Serviço finalizado, fale com a loja |
| Marcado na tela interna | Pronto para retirada |
| Status desconhecido | Em atendimento, fale com a loja |

Esses 4 status são os que apareciam em 23/12/2026. Podem existir outros.

**Quando considerar que uma OS sumiu:** só depois de 2 leituras seguidas, bem-sucedidas, sem ela. Se o quadro estiver fora do ar, der erro ou vier sem nenhum cartão, a leitura falhou: mantenha tudo como estava. Se a OS voltar ao quadro, volta a valer o status de lá.

## Liberação da constatação

- A constatação (`obs`) começa como **pendente**. Alguém da loja lê e clica em "liberar para o cliente".
- Se o texto mudar depois de liberado, volta para pendente e some da página do cliente até nova revisão.
- Motivo: é um campo livre, e alguém pode anotar uma senha ali.

## Acesso do cliente

Duas formas, sem precisar imprimir nada:

1. **Número da OS + código de 4 caracteres** (exemplo: OS `44462`, código `K7M4`). O código pode ser anotado na via do cliente ou enviado por mensagem.
2. **Link direto**, para a loja copiar e mandar por WhatsApp. Usa um código longo próprio, diferente do código curto.

- O número da OS sozinho **nunca** basta: os números são fáceis de adivinhar, e qualquer um veria a OS de outro cliente.
- Gerar o código curto com `secrets.choice`, sem caracteres que confundem (`0`, `O`, `1`, `I`, `L`). Aceitar letras minúsculas na digitação.
- Depois de 5 erros na mesma OS, bloquear a consulta por código dessa OS por 15 minutos. O link direto continua funcionando.

## Segurança

- O link direto usa `secrets.token_urlsafe(16)`, nunca o número da OS.
- OS inexistente e código errado mostram a **mesma** mensagem, sem revelar se a OS existe.
- Mostrar textos com o escape automático do Jinja2 ligado. Não usar `| safe`.
- A tela interna nunca vai para a internet e precisa de senha.
- O quadro da loja nunca pode ser exposto na internet.
- Senhas e chaves ficam no `.env`, fora do Git. O banco e o HTML real do quadro também.
- Testes usam só dados fictícios.

## Tecnologias

Python, `requests` (baixar a página), `beautifulsoup4` (ler o HTML), `sqlite3` (já vem no Python), FastAPI com Jinja2 (páginas), `pytest` (testes).

```
acompanhamento-os/
  CLAUDE.md
  leitor.py        lê o quadro e devolve as OS
  banco.py         salva e consulta no SQLite
  updater.py       lê e salva a cada 5 minutos
  acessos.py       gera os códigos de cada OS
  status.py        traduz o status para o cliente
  app.py           páginas do cliente e tela interna
  templates/
  tests/           com quadro_ficticio.html
```

Crie cada arquivo só quando a etapa precisar dele.

## Etapas

### 1. Leitor
- [x] Criar o ambiente virtual e um `quadro_ficticio.html` com 3 OS inventadas
- [x] Ler o HTML fictício e extrair o JSON de cada cartão
- [x] Manter só os campos permitidos
- [x] Tratar as datas e o `0000-00-00`
- [x] Baixar a página real, com tempo limite e tratamento de erro
- [x] Salvar no SQLite sem duplicar a OS
- [x] Detectar OS que sumiu
- [x] Repetir a cada 5 minutos

**Pronto quando:** o banco bate com o quadro e não contém nenhum campo proibido.

### 2. Página local
- [x] Gerar o código curto e o código do link de cada OS
- [x] Tela de consulta: número da OS + código, com bloqueio após 5 erros
- [x] Traduzir o status
- [ ] Página do cliente, pensada primeiro para celular
- [ ] Tela interna com senha: liberar constatação e marcar "pronto para retirada"

**Pronto quando:** dá para abrir a página pelo celular no Wi-Fi da loja.

### 3. Entrega do acesso ao cliente
- [ ] Na tela interna, buscar a OS e ver o código curto em destaque
- [ ] Botão "copiar mensagem", com o número da OS, o código e o link prontos para colar no WhatsApp
- [ ] Endereço base do link configurável no `.env`

Usar só em teste: não passar links a clientes antes da etapa 4, porque o endereço vai mudar.

### 4. Internet
**Só começar com a autorização do dono da loja.** Avisar também quem fez o quadro.
- [ ] Escolher a hospedagem
- [ ] O PC da loja **envia** os dados para fora, por HTTPS e com chave. Nenhuma porta da rede é aberta
- [ ] Enviar só o que o cliente pode ver. Constatação pendente não sai da loja
- [ ] Limitar também as tentativas por endereço IP
- [ ] Definir com o dono por quanto tempo guardar OS finalizadas

## Fora do escopo por enquanto

QR Code e etiqueta impressa (opcional no futuro: é só transformar o link direto em imagem), aprovar orçamento pela página, pagamento, envio automático de WhatsApp, login de cliente e acesso direto ao banco da Bruning.

## Progresso

- Etapa atual: 2 (página local). Etapa 1 concluída em 23/12/2026: o banco bateu com o quadro (39 OS iguais, 1 sumida detectada de verdade) e não tem campo proibido.
- Última tarefa concluída (24/12/2026): bloqueio após 5 erros. Tabela `tentativas` (`id_os`, `erros`, `ultimo_erro` em segundos); `registrar_erro`, `limpar_erros` e `esta_bloqueada` em `acessos.py`. Testadas; ainda não usadas por nenhuma página.
- Antes disso: `consultar_os(conexao, id_os: int, codigo: str) -> dict | None` em `acessos.py`, com `JOIN`. Devolve `id_os`, `status_desc` (já traduzido), `equipamento` e `prazo` (data ou `None`), nunca `obs`. Código errado, OS inexistente e código de outra OS devolvem `None`. O final foi resolvido com ele (degrau 5).
- Antes disso: `traduzir_status(status_desc, ausencias) -> str` em `status.py`.
- Antes disso: códigos de acesso. Tabela `acessos` (`id_os`, `codigo`, `token`) criada em `criar_tabela`; `gerar_codigo() -> str` e `criar_acessos(conexao)` em `acessos.py`; `atualizar` chama `criar_acessos` depois de `salvar_os`. Um código já criado nunca muda. Não imprimir códigos de OS reais. Feita com lacunas (degrau 4).
- Antes disso: `updater.py`, com `atualizar(conexao)` e o laço. Falha de rede não muda o banco. Em `ler_quadro`, um cartão quebrado faz a leitura inteira falhar (não pular só ele, senão a OS ganharia ausência).
- Antes disso: detectar OS que sumiu, com a coluna `ausencias` da tabela `os`. A cada leitura boa, `salvar_os` soma 1 em todas e zera quem está no quadro; lista vazia ou `None` não muda nada. **OS sumida = `ausencias >= 2`.** Testada com dados fictícios e com o quadro real (46 OS, 0 ausências).
- Antes disso: `criar_tabela(conexao)` e `salvar_os(conexao, cartoes)` em `banco.py`. Tabela `os` com os 6 campos permitidos, `id_os` como chave primária. Testada: salvar 2 vezes atualiza sem duplicar; `dados.db` com as 46 OS reais. Manter `ON CONFLICT ... DO UPDATE`, nunca `INSERT OR REPLACE`: ele apaga a linha e levaria junto os códigos de acesso e a liberação da constatação.
- Antes disso: `baixar_pagina(url: str) -> str | None` e `ler_quadro(url: str) -> list[dict] | None` em `leitor.py`. `None` significa leitura falhou (erro de rede ou nenhum cartão). Quadro real em 23/12/2026: 46 OS, `id_os` inteiro e sem repetição, só os 4 status conhecidos, 17 sem nenhuma data de prazo (a página precisa tratar isso).
- Antes disso: `DATAS_VAZIAS` e `escolher_prazo(cartao: dict) -> str | None` em `leitor.py`, testada com as 3 OS fictícias e com `{}`.
- Antes disso: `CAMPOS_PERMITIDOS` e `filtrar_campos(cartao: dict) -> dict` em `leitor.py`, já usada por `ler_cartoes`. Testada com o HTML fictício: 3 OS diferentes, só com os 6 campos permitidos. Feita com passo a passo em comentários (degrau 3).
- Antes disso: `ler_cartoes(html: str) -> list[dict]` (degrau 4, com lacunas); ambiente virtual `.venv` + `requirements.txt` + repositório Git privado no GitHub (branch `main`, push feito). `tests/quadro_ficticio.html` criado (3 OS: 90001 normal, 90002 sem `data_prazo_entrega` e com "senha" na `obs`, 90003 status desconhecido; todas com `observacao_status` e `cliente` para testar vazamento).
- Tarefa em andamento: `app.py` com FastAPI: `GET /` mostra `consulta.html`; `POST /consulta` chama `consultar_os` e mostra `ordem.html` (variável `ordem`) ou `consulta.html` com `erro`. Usa `BANCO = "teste.db"`, banco fictício fora do Git: 90001/`K7M4`, 90002/`W8P3`, 90003/`T5R9`. `consulta.html` sem CSS + `GET /`: feito (24/12/2026). `POST /consulta` + `ordem.html`: feito (24/12/2026; o Claude escreveu o `ordem.html` e o trecho do `erro`, a pedido dele). Bloqueio ligado na `/consulta` e CSS em `static/style.css`: feitos e testados (24/12/2026; o Claude completou o CSS a pedido dele). Agora: `formatar_data` em `status.py` e `validar_numero` em `acessos.py` (hoje letras dão 422 em JSON e número enorme dá erro 500). Antes de usar o `dados.db` na página: rodar o `updater.py`, porque ele ainda não tem a tabela `tentativas`. O Arthur escreve tudo.
- Próxima tarefa: usar o bloqueio na `/consulta`, contando erros também de OS que não existe, senão o bloqueio revelaria quais existem. Só depois disso trocar `BANCO` para `dados.db`. Tratar também número de OS inválido ou grande demais.
- **A partir dos códigos, nunca mais apagar o `dados.db`**: os clientes perderiam o acesso.
- Conceitos já vistos: ambiente virtual (`python -m venv`, `Activate.ps1`), `pip install` e `pip freeze > requirements.txt`, `.gitignore` antes do primeiro commit, `git init/status/add/commit`, `git remote add origin`, `git branch -M main`, `git push -u`, como ler os erros `src refspec ... does not match any` (branch local com outro nome ou sem commit) e `'origin' does not appear to be a git repository` (remoto não cadastrado). Praticados com lacunas: `select`, atributo como texto, `json.loads`, `append`, `return` de lista. Praticados com mais autonomia: montar um dicionário com `for` + `if ... in`, uma função chamar outra, `return` dentro ou fora do `for` (acertou que daria 1). Explicados após erro dele: variável global x local, `def` só define e não executa, `KeyError` (confundiu com `IndentationError`).
- Lembrete: manter o repositório do GitHub **privado** até a etapa 4 (este arquivo cita o IP interno da loja).
