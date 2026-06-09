import html
import os
import re
import shutil
import unicodedata
from collections import OrderedDict

import requests
import urllib3


ARQUIVO_NOMES_DECK = "nome_deck.txt"
NOME_ARQUIVO_DECK = "deck.txt"
PASTA_MEUS_DECKS = "Meus starter decks - Guia"
PASTA_CARTAS_AVULSAS = "cartas avulsas"
PASTA_DECKS_TXT = "Meus starter decks.txt"
PASTA_DESCRICOES = "Descricoes"
PASTA_IMAGENS = "Imagens"
FANDOM_API = "https://yugioh.fandom.com/api.php"
TIMEOUT_SEGUNDOS = 30
ARQUIVOS_TXT_SUPORTE = {
    "deck.txt",
    "novo deck.txt",
    "como jogar e combos.txt",
    "relatorio montagem.txt",
    "relatorio_montagem.txt",
    "sobras.txt",
}

# Uso local/teste: evita falha em redes com certificado corporativo/self-signed.
VERIFICAR_SSL = False
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

HEADERS = {
    "User-Agent": "Mozilla/5.0 yugioh-deck-images/1.0",
}


def limpar_nome_pasta(nome):
    nome = nome.replace("&", "and")
    nome = re.sub(r"[-_]+", " ", nome)
    nome = re.sub(r"[()]", "", nome)
    nome = re.sub(r'[\\/*?:"<>|]', "", nome)
    nome = re.sub(r"\s+", " ", nome.strip())
    return nome.rstrip(" .")


def limpar_nome_arquivo(nome):
    nome = nome.replace("_", " ")
    nome = re.sub(r'[\\/*?:"<>|]', "", nome)
    nome = re.sub(r"\s+", " ", nome.strip())
    return nome.rstrip(" .")


def nome_exibicao_deck(titulo_deck):
    nome = re.sub(r"^Structure Deck:\s*", "", titulo_deck, flags=re.IGNORECASE)
    return limpar_nome_pasta(nome)


def normalizar_texto(texto):
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ascii", "ignore").decode("ascii")
    texto = re.sub(r"[^a-zA-Z0-9]+", " ", texto)
    return re.sub(r"\s+", " ", texto).strip().lower()


def tokens_busca(texto):
    return set(re.findall(r"[a-z0-9]+", normalizar_texto(texto)))


def nomes_correspondem(consulta, candidato):
    tokens_consulta = tokens_busca(consulta)
    tokens_candidato = tokens_busca(candidato)

    if not tokens_consulta or not tokens_candidato:
        return False

    return (
        normalizar_texto(consulta) == normalizar_texto(candidato)
        or tokens_consulta <= tokens_candidato
        or tokens_candidato <= tokens_consulta
    )


def request_get(url, params=None):
    return requests.get(
        url,
        params=params,
        timeout=TIMEOUT_SEGUNDOS,
        verify=VERIFICAR_SSL,
        headers=HEADERS,
    )


def chamar_fandom_api(params):
    params = {
        "format": "json",
        "formatversion": "2",
        **params,
    }

    try:
        response = request_get(FANDOM_API, params=params)

        if response.status_code == 403:
            print("Acesso bloqueado pela rede/API da Fandom (HTTP 403).")
            return None

        response.raise_for_status()
        return response.json()
    except requests.exceptions.SSLError as erro:
        print(f"Erro de certificado SSL: {erro}")
    except requests.exceptions.ConnectionError as erro:
        print(f"Erro de conexao: {erro}")
    except requests.exceptions.Timeout:
        print("Tempo limite excedido.")
    except requests.exceptions.RequestException as erro:
        print(f"Erro de requisicao: {erro}")
    except ValueError:
        print("A resposta da API nao veio em JSON.")

    return None


def ler_nomes_deck():
    if not os.path.exists(ARQUIVO_NOMES_DECK):
        print(f"Arquivo {ARQUIVO_NOMES_DECK} nao encontrado.")
        return []

    with open(ARQUIVO_NOMES_DECK, "r", encoding="utf-8") as arquivo:
        nomes = []

        for linha in arquivo:
            linha = linha.strip()

            if linha and not linha.startswith("#"):
                nomes.append(linha)

    return nomes


def listar_pastas(caminho_base):
    if not os.path.isdir(caminho_base):
        return []

    return [
        nome
        for nome in os.listdir(caminho_base)
        if os.path.isdir(os.path.join(caminho_base, nome))
        and nome.lower() != PASTA_CARTAS_AVULSAS.lower()
    ]


def deck_esta_organizado(pasta_deck):
    if not os.path.isdir(pasta_deck):
        return False

    pasta_descricoes = os.path.join(pasta_deck, PASTA_DESCRICOES)
    pasta_imagens = os.path.join(pasta_deck, PASTA_IMAGENS)

    if os.path.isdir(pasta_descricoes):
        tem_descricao = any(
            arquivo.is_file() and re.search(r"\.txt$", arquivo.name, re.IGNORECASE)
            for arquivo in os.scandir(pasta_descricoes)
        )
    else:
        tem_descricao = any(
            arquivo.is_file()
            and arquivo.name.lower() not in ARQUIVOS_TXT_SUPORTE
            and re.search(r"\.txt$", arquivo.name, re.IGNORECASE)
            for arquivo in os.scandir(pasta_deck)
        )

    if os.path.isdir(pasta_imagens):
        tem_imagem = any(
            arquivo.is_file()
            and re.search(r"\.(png|jpg|jpeg|webp|img)$", arquivo.name, re.IGNORECASE)
            for arquivo in os.scandir(pasta_imagens)
        )
    else:
        tem_imagem = any(
            arquivo.is_file()
            and re.search(r"\.(png|jpg|jpeg|webp|img)$", arquivo.name, re.IGNORECASE)
            for arquivo in os.scandir(pasta_deck)
        )

    return tem_descricao and tem_imagem


def encontrar_deck_processado(nome_deck):
    pastas = set(listar_pastas(PASTA_MEUS_DECKS) + listar_pastas(PASTA_DECKS_TXT))

    for pasta in pastas:
        if not nomes_correspondem(nome_deck, pasta):
            continue

        pasta_imagens = os.path.join(PASTA_MEUS_DECKS, pasta)

        if deck_esta_organizado(pasta_imagens):
            return pasta

    return None


def buscar_titulo_deck(nome_deck):
    data = chamar_fandom_api(
        {
            "action": "query",
            "list": "search",
            "srsearch": nome_deck,
            "srlimit": 10,
        }
    )

    resultados = data.get("query", {}).get("search", []) if data else []

    if not resultados:
        print(f"Nenhum deck encontrado para: {nome_deck}")
        return None

    tokens_consulta = tokens_busca(nome_deck)
    melhor_titulo = None
    melhor_pontuacao = -1

    for resultado in resultados:
        titulo = resultado["title"]
        titulo_normalizado = normalizar_texto(titulo)
        tokens_titulo = tokens_busca(titulo)
        pontuacao = len(tokens_consulta & tokens_titulo)

        if "deck" in titulo_normalizado:
            pontuacao += 4

        if "structure deck" in titulo_normalizado:
            pontuacao += 2

        if "booster pack" in titulo_normalizado:
            pontuacao -= 2

        if normalizar_texto(nome_deck) in titulo_normalizado:
            pontuacao += 3

        if pontuacao > melhor_pontuacao:
            melhor_titulo = titulo
            melhor_pontuacao = pontuacao

    return melhor_titulo


def buscar_wikitexto(titulos):
    if isinstance(titulos, str):
        titulos = [titulos]

    data = chamar_fandom_api(
        {
            "action": "query",
            "titles": "|".join(titulos),
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
        }
    )

    if not data:
        return None, None

    paginas = data.get("query", {}).get("pages", [])

    for pagina in paginas:
        if pagina.get("missing"):
            continue

        revisoes = pagina.get("revisions") or []

        if not revisoes:
            continue

        slots = revisoes[0].get("slots", {})
        conteudo = slots.get("main", {}).get("content")

        if conteudo:
            return pagina["title"], conteudo

    return None, None


def buscar_titulo_lista_deck(titulo_deck):
    candidatos = [
        f"Set Card Lists:{titulo_deck} (TCG-EN)",
        f"Set Card Lists:{titulo_deck} (TCG-PT)",
        f"Set Card Lists:{titulo_deck}",
    ]

    titulo, wikitexto = buscar_wikitexto(candidatos)

    if titulo and wikitexto:
        return titulo, wikitexto

    data = chamar_fandom_api(
        {
            "action": "query",
            "list": "search",
            "srsearch": f"Set Card Lists {titulo_deck}",
            "srlimit": 10,
        }
    )

    resultados = data.get("query", {}).get("search", []) if data else []

    for resultado in resultados:
        titulo_resultado = resultado["title"]

        if titulo_resultado.startswith("Set Card Lists:"):
            titulo, wikitexto = buscar_wikitexto(titulo_resultado)

            if titulo and wikitexto:
                return titulo, wikitexto

    return None, None


def adicionar_carta(cartas, nome_carta, quantidade):
    nome_carta = limpar_texto_lista(nome_carta)

    if not nome_carta:
        return

    cartas[nome_carta] = cartas.get(nome_carta, 0) + quantidade


def limpar_texto_lista(texto):
    texto = html.unescape(texto or "")
    texto = re.sub(r"<[^>]+>", "", texto)
    texto = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", texto)
    texto = re.sub(r"'{2,}", "", texto)
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def parsear_lista_set_list(wikitexto):
    cartas = OrderedDict()

    for linha in wikitexto.splitlines():
        linha = linha.strip()

        if not linha or linha.startswith("{{") or linha.startswith("}}"):
            continue

        if not re.match(r"^[A-Za-z0-9][A-Za-z0-9!-]*;", linha):
            continue

        trecho = linha.split("//", 1)[0].strip().rstrip(";")
        partes = [parte.strip() for parte in trecho.split(";")]

        if len(partes) < 2:
            continue

        nome_carta = partes[1]
        quantidade = 1

        if len(partes) >= 4 and partes[3].isdigit():
            quantidade = int(partes[3])

        adicionar_carta(cartas, nome_carta, quantidade)

    return cartas


def parsear_lista_wikitable(wikitexto):
    cartas = OrderedDict()
    blocos = re.split(r"\n\|-\n", wikitexto)

    for bloco in blocos:
        colunas = []

        for linha in bloco.splitlines():
            linha = linha.strip()

            if not linha.startswith("|"):
                continue

            if linha.startswith(("{|", "|-", "|}")):
                continue

            valor = linha[1:].strip()

            if not valor or valor.startswith("class="):
                continue

            colunas.append(limpar_texto_lista(valor))

        if len(colunas) < 5:
            continue

        if not re.search(r"[A-Z0-9]+-[A-Z0-9]+", colunas[0], re.IGNORECASE):
            continue

        quantidade = int(colunas[-1]) if colunas[-1].isdigit() else 1
        adicionar_carta(cartas, colunas[1], quantidade)

    return cartas


def parsear_lista_deck(wikitexto):
    cartas = parsear_lista_set_list(wikitexto)

    if cartas:
        return cartas

    return parsear_lista_wikitable(wikitexto)


def caminho_pasta_imagens(nome_deck):
    return os.path.join(PASTA_MEUS_DECKS, limpar_nome_pasta(nome_deck))


def caminho_pasta_txt(nome_deck):
    return os.path.join(PASTA_DECKS_TXT, limpar_nome_pasta(nome_deck))


def salvar_deck_txt(cartas, pasta_txt):
    os.makedirs(pasta_txt, exist_ok=True)
    caminho = os.path.join(pasta_txt, NOME_ARQUIVO_DECK)

    with open(caminho, "w", encoding="utf-8") as arquivo:
        for nome_carta, quantidade in cartas.items():
            arquivo.write(f"{quantidade}x {nome_carta}\n")

    return caminho


def interpretar_linha_deck(linha, numero_linha):
    match = re.match(r"^\s*(\d+)\s*x\s+(.+?)\s*$", linha, re.IGNORECASE)

    if not match:
        print(f"Linha {numero_linha} invalida: {linha}")
        return None

    quantidade = int(match.group(1))
    nome_carta = match.group(2).strip()

    if quantidade <= 0 or not nome_carta:
        print(f"Linha {numero_linha} invalida: {linha}")
        return None

    return quantidade, nome_carta


def ler_deck_txt(caminho):
    if not os.path.exists(caminho):
        print(f"Arquivo {caminho} nao encontrado.")
        return []

    with open(caminho, "r", encoding="utf-8") as arquivo:
        linhas = arquivo.readlines()

    if not any(linha.strip() for linha in linhas):
        print(f"Arquivo {caminho} vazio.")
        return []

    cartas = []

    for numero_linha, linha in enumerate(linhas, start=1):
        linha = linha.strip()

        if not linha:
            continue

        carta = interpretar_linha_deck(linha, numero_linha)

        if carta:
            cartas.append(carta)

    return cartas


def extrair_campos_card_table(wikitexto):
    campos = {}
    campo_atual = None

    for linha in wikitexto.splitlines():
        if linha.startswith("|") and "=" in linha:
            chave, valor = linha[1:].split("=", 1)
            campo_atual = chave.strip()
            campos[campo_atual] = valor.strip()
        elif campo_atual and linha.strip() and not linha.startswith("{{"):
            campos[campo_atual] += "\n" + linha.strip()

    return campos


def limpar_wikitexto(texto):
    texto = html.unescape(texto or "")
    texto = re.sub(r"<br\s*/?>", "\n", texto, flags=re.IGNORECASE)
    texto = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", r"\1", texto)
    texto = re.sub(r"\{\{[^{}]*\}\}", "", texto)
    texto = re.sub(r"<[^>]+>", "", texto)
    texto = re.sub(r"[ \t]+\n", "\n", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def campos_tipo_monstro(campos):
    tipos = []

    for chave, valor in campos.items():
        if re.match(r"^type\d*$", chave):
            tipos.append(limpar_wikitexto(valor))

    return [tipo for tipo in tipos if tipo]


def classificar_carta(campos):
    card_type = limpar_wikitexto(campos.get("card_type"))

    if card_type in ("Spell", "Trap"):
        propriedade = limpar_wikitexto(campos.get("property"))
        tipo = f"{card_type} / {propriedade}" if propriedade else card_type
        return "magia_armadilha", "Magia-Armadilha", tipo

    tipos_monstro = campos_tipo_monstro(campos)
    tipo = "Monster"

    if tipos_monstro:
        tipo = "Monster / " + " / ".join(tipos_monstro)

    tipos_normalizados = {tipo.lower() for tipo in tipos_monstro}
    tipos_extra_deck = {"fusion", "synchro", "xyz", "link"}

    if tipos_normalizados & tipos_extra_deck:
        return "deck_adicional", "Deck Adicional", tipo

    return "monstro", "Monstro", tipo


def buscar_detalhes_carta(nome_carta):
    data = chamar_fandom_api(
        {
            "action": "query",
            "titles": nome_carta,
            "prop": "revisions|pageimages",
            "rvprop": "content",
            "rvslots": "main",
            "pithumbsize": 600,
        }
    )

    paginas = data.get("query", {}).get("pages", []) if data else []

    if not paginas or paginas[0].get("missing"):
        print(f"Carta nao encontrada na Fandom: {nome_carta}")
        return None

    pagina = paginas[0]
    revisoes = pagina.get("revisions") or []

    if not revisoes:
        print(f"Pagina sem conteudo para a carta: {nome_carta}")
        return None

    wikitexto = revisoes[0].get("slots", {}).get("main", {}).get("content", "")
    campos = extrair_campos_card_table(wikitexto)

    nome_real = limpar_wikitexto(campos.get("name")) or pagina["title"]
    descricao = (
        campos.get("pt_lore")
        or campos.get("lore")
        or campos.get("description")
        or "Descricao nao encontrada."
    )

    grupo, grupo_label, tipo = classificar_carta(campos)

    imagem_url = pagina.get("thumbnail", {}).get("source")

    if not imagem_url:
        imagem_url = buscar_imagem_por_nome_arquivo(campos.get("image"))

    return {
        "nome": nome_real,
        "tipo": tipo,
        "grupo": grupo,
        "grupo_label": grupo_label,
        "descricao": limpar_wikitexto(descricao),
        "imagem_url": imagem_url,
    }


def buscar_imagem_por_nome_arquivo(nome_arquivo):
    nome_arquivo = (nome_arquivo or "").strip()

    if not nome_arquivo:
        return None

    prefixo = nome_arquivo.split("-", 1)[0]
    partes = nome_arquivo.split("-")
    codigo_set = partes[1].lower() if len(partes) > 1 else ""

    data = chamar_fandom_api(
        {
            "action": "query",
            "list": "allimages",
            "aifrom": prefixo,
            "aiprop": "url",
            "ailimit": 50,
        }
    )

    imagens = data.get("query", {}).get("allimages", []) if data else []
    candidatas = [
        imagem
        for imagem in imagens
        if imagem.get("name", "").lower().startswith(prefixo.lower())
    ]

    if not candidatas:
        return None

    def pontuar(imagem):
        nome = imagem.get("name", "").lower()
        pontuacao = 0

        if nome == nome_arquivo.lower():
            pontuacao += 100

        if codigo_set and f"-{codigo_set}-" in nome:
            pontuacao += 20

        if "-en-" in nome:
            pontuacao += 10

        if "-jp-" in nome:
            pontuacao += 5

        if "-1e" in nome or "-ue" in nome:
            pontuacao += 2

        return pontuacao

    melhor = max(candidatas, key=pontuar)
    return melhor.get("url")


def url_imagem_original(url):
    if not url:
        return url

    if "format=original" in url:
        return url

    separador = "&" if "?" in url else "?"
    return f"{url}{separador}format=original"


def extensao_por_content_type(content_type):
    content_type = (content_type or "").lower()

    if "png" in content_type:
        return ".png"

    if "jpeg" in content_type or "jpg" in content_type:
        return ".jpg"

    if "webp" in content_type:
        return ".webp"

    return ".img"


def montar_nome_base(tipo_arquivo, nome_carta):
    return limpar_nome_arquivo(nome_carta)


def baixar_imagem(nome_carta, imagem_url, pasta_imagens, nome_base):
    if not imagem_url:
        print(f"Imagem nao encontrada para: {nome_carta}")
        return False

    try:
        response = request_get(url_imagem_original(imagem_url))

        if response.status_code == 403:
            print(f"Acesso bloqueado ao baixar imagem de {nome_carta} (HTTP 403).")
            return False

        response.raise_for_status()
        extensao = extensao_por_content_type(response.headers.get("content-type"))
        nome_arquivo = f"{nome_base}{extensao}"
        caminho = os.path.join(pasta_imagens, nome_arquivo)

        with open(caminho, "wb") as arquivo:
            arquivo.write(response.content)

        print(f"Imagem salva: {nome_arquivo}")
        return True
    except requests.exceptions.RequestException as erro:
        print(f"Erro ao baixar imagem de {nome_carta}: {erro}")

    return False


def salvar_descricao(nome_carta, quantidade, detalhes, pasta_imagens, nome_base):
    nome_arquivo = f"{nome_base}.txt"
    caminho = os.path.join(pasta_imagens, nome_arquivo)

    conteudo = (
        f"Nome: {detalhes['nome']}\n"
        f"Quantidade no deck: {quantidade}\n"
        f"Tipo: {detalhes['tipo']}\n\n"
        f"Descricao:\n{detalhes['descricao']}\n"
    )

    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(conteudo)

    print(f"Descricao salva: {nome_arquivo}")


def gerar_deck_txt_por_nome(nome_deck):
    titulo_deck = buscar_titulo_deck(nome_deck)

    if not titulo_deck:
        return None

    print(f"Deck encontrado: {titulo_deck}")

    titulo_lista, wikitexto = buscar_titulo_lista_deck(titulo_deck)

    if not titulo_lista or not wikitexto:
        print(f"Lista de cartas nao encontrada para: {titulo_deck}")
        return None

    print(f"Lista usada: {titulo_lista}")

    cartas = parsear_lista_deck(wikitexto)

    if not cartas:
        print("Nao foi possivel interpretar a lista de cartas do deck.")
        return None

    nome_deck_final = nome_exibicao_deck(titulo_deck)
    pasta_txt = caminho_pasta_txt(nome_deck_final)
    caminho_deck_txt = salvar_deck_txt(cartas, pasta_txt)
    print(f"{caminho_deck_txt} atualizado com {len(cartas)} cartas unicas.")
    return nome_deck_final, caminho_deck_txt


def chave_ordem_carta(item):
    ordem_grupo = {
        "monstro": 0,
        "magia_armadilha": 1,
        "deck_adicional": 2,
    }
    return ordem_grupo.get(item["detalhes"]["grupo"], 99), item["ordem"]


def limpar_arquivos_gerados(pasta_imagens):
    if not os.path.isdir(pasta_imagens):
        return

    for arquivo in os.scandir(pasta_imagens):
        if arquivo.is_dir() and arquivo.name.lower() in {
            PASTA_DESCRICOES.lower(),
            PASTA_IMAGENS.lower(),
        }:
            shutil.rmtree(arquivo.path)
            continue

        if not arquivo.is_file():
            continue

        nome = arquivo.name
        caminho = arquivo.path
        eh_status_antigo = nome == "_deck_gerado.txt"
        eh_arquivo_ordenado = re.match(
            r"^\d{3} - (descricao|imagem) - .+",
            nome,
            re.IGNORECASE,
        )
        eh_descricao_nova = re.match(r"^descricao - .+\.txt$", nome, re.IGNORECASE)
        eh_descricao_antiga = nome.endswith(" - descricao.txt")
        eh_descricao_atual = (
            re.search(r"\.txt$", nome, re.IGNORECASE)
            and nome.lower()
            not in ARQUIVOS_TXT_SUPORTE
        )
        eh_imagem = re.search(r"\.(png|jpg|jpeg|webp|img)$", nome, re.IGNORECASE)

        if eh_status_antigo or eh_arquivo_ordenado or eh_descricao_nova or eh_descricao_antiga or eh_descricao_atual or eh_imagem:
            os.remove(caminho)


def baixar_cartas_do_deck(nome_deck, cartas):
    pasta_deck = caminho_pasta_imagens(nome_deck)
    pasta_descricoes = os.path.join(pasta_deck, PASTA_DESCRICOES)
    pasta_imagens = os.path.join(pasta_deck, PASTA_IMAGENS)
    os.makedirs(pasta_deck, exist_ok=True)

    itens = []
    total_imagens = 0
    total_descricoes = 0
    total_erros = 0

    for ordem, (quantidade, nome_carta) in enumerate(cartas, start=1):
        print(f"Buscando {quantidade}x {nome_carta}...")
        detalhes = buscar_detalhes_carta(nome_carta)

        if not detalhes:
            total_erros += 1
            continue

        itens.append(
            {
                "ordem": ordem,
                "quantidade": quantidade,
                "nome_saida": detalhes["nome"] or nome_carta,
                "detalhes": detalhes,
            }
        )

    itens_ordenados = sorted(itens, key=chave_ordem_carta)

    if not itens_ordenados:
        print("Nenhum detalhe de carta foi encontrado. Pasta mantida sem alteracoes.")
        return

    limpar_arquivos_gerados(pasta_deck)
    os.makedirs(pasta_descricoes, exist_ok=True)
    os.makedirs(pasta_imagens, exist_ok=True)

    for item in itens_ordenados:
        detalhes = item["detalhes"]
        nome_base = montar_nome_base(
            "descricao",
            item["nome_saida"],
        )

        salvar_descricao(
            item["nome_saida"],
            item["quantidade"],
            detalhes,
            pasta_descricoes,
            nome_base,
        )
        total_descricoes += 1

    for item in itens_ordenados:
        detalhes = item["detalhes"]
        nome_base = montar_nome_base(
            "imagem",
            item["nome_saida"],
        )

        if baixar_imagem(
            item["nome_saida"],
            detalhes["imagem_url"],
            pasta_imagens,
            nome_base,
        ):
            total_imagens += 1
        else:
            total_erros += 1

    print(f"Total de imagens salvas: {total_imagens}")
    print(f"Total de descricoes salvas: {total_descricoes}")

    if total_erros:
        print(f"Total de cartas com erro: {total_erros}")

    if total_imagens or total_descricoes:
        print("Deck gerado com sucesso!")
    else:
        print("Nenhum arquivo foi gerado.")


def processar_deck(nome_deck):
    print(f"\nNome do deck informado: {nome_deck}")

    deck_existente = encontrar_deck_processado(nome_deck)

    if deck_existente:
        print(f"Deck ja existe, pulando: {deck_existente}")
        return

    resultado = gerar_deck_txt_por_nome(nome_deck)

    if not resultado:
        return

    nome_deck_final, caminho_deck_txt = resultado
    cartas = ler_deck_txt(caminho_deck_txt)

    if not cartas:
        print("Nenhuma carta valida para baixar.")
        return

    baixar_cartas_do_deck(nome_deck_final, cartas)


def main():
    os.makedirs(PASTA_MEUS_DECKS, exist_ok=True)
    os.makedirs(os.path.join(PASTA_MEUS_DECKS, PASTA_CARTAS_AVULSAS), exist_ok=True)
    os.makedirs(PASTA_DECKS_TXT, exist_ok=True)

    nomes_deck = ler_nomes_deck()

    if not nomes_deck:
        print(f"Nenhum deck informado em {ARQUIVO_NOMES_DECK}.")
        return

    for nome_deck in nomes_deck:
        processar_deck(nome_deck)


if __name__ == "__main__":
    main()
