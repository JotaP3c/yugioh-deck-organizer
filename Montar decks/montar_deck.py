import re
import shutil
import sys
import unicodedata
from collections import Counter, OrderedDict
from difflib import SequenceMatcher
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PASTA_DECKS_TXT = ROOT / "Meus starter decks.txt"
PASTA_MEUS_DECKS = ROOT / "Meus starter decks - Guia"
PASTA_SAIDA = Path(__file__).resolve().parent
PASTA_COMBOS = PASTA_SAIDA / "Combos"
PASTA_DESCRICOES = "Descricoes"
PASTA_IMAGENS = "Imagens"

MIN_MAIN_DECK = 40
MAX_MAIN_DECK = 60
MAX_EXTRA_DECK = 15
MAX_COPIAS = 3

GRUPOS_ORDEM = {
    "Monstro": 0,
    "Magia-Armadilha": 1,
    "Deck Adicional": 2,
}

REGEX_LINHA_DECK = re.compile(r"^\s*(\d+)\s*x\s+(.+?)\s*$", re.IGNORECASE)
REGEX_DESCRICAO_ANTIGA = re.compile(r"^\d{3} - descricao - (.+?) - (.+)\.txt$", re.IGNORECASE)
REGEX_IMAGEM_ANTIGA = re.compile(r"^\d{3} - imagem - (.+?) - (.+)\.(png|jpg|jpeg|webp)$", re.IGNORECASE)
REGEX_DESCRICAO_NOVA = re.compile(r"^descricao - (.+)\.txt$", re.IGNORECASE)
REGEX_IMAGEM_NOVA = re.compile(r"^imagem - (.+)\.(png|jpg|jpeg|webp)$", re.IGNORECASE)
REGEX_CARACTERES_INVALIDOS = re.compile(r'[<>:"/\\|?*]')

ARQUIVOS_TXT_SUPORTE = {
    "deck.txt",
    "novo deck.txt",
    "como jogar e combos.txt",
    "relatorio montagem.txt",
    "relatorio_montagem.txt",
    "sobras.txt",
}

PALAVRAS_IGNORADAS = {
    "a",
    "all",
    "and",
    "deck",
    "edition",
    "foil",
    "of",
    "saga",
    "structure",
    "the",
    "with",
}

STAPLES = {
    "Ash Blossom & Joyous Spring": 90,
    "Effect Veiler": 82,
    "Infinite Impermanence": 88,
    "Nibiru, the Primal Being": 84,
    "Called by the Grave": 86,
    "Super Polymerization": 84,
    "Dark Ruler No More": 82,
    "Raigeki": 78,
    "Book of Eclipse": 74,
    "Twin Twisters": 70,
    "Solemn Warning": 72,
    "Dimensional Barrier": 78,
    "Compulsory Evacuation Device": 66,
    "Monster Reborn": 72,
    "One for One": 74,
    "Foolish Burial": 78,
    "Gold Sarcophagus": 70,
    "Reinforcement of the Army": 80,
    "Pot of Duality": 64,
}

PERFIS = [
    {
        "id": "blue-eyes",
        "aliases": [
            "blue eyes",
            "blue-eyes",
            "blue eyes destiny",
            "blue eyes white destiny",
            "saga of blue eyes",
            "saga of blue-eyes",
        ],
        "nome_saida": "Deck unificado blue eyes",
        "main": OrderedDict(
            [
                ("Blue-Eyes White Dragon", 3),
                ("Blue-Eyes Alternative White Dragon", 1),
                ("Blue-Eyes Jet Dragon", 1),
                ("Blue-Eyes Abyss Dragon", 1),
                ("Dragon Spirit of White", 1),
                ("Blue-Eyes Chaos MAX Dragon", 1),
                ("Blue-Eyes Chaos Dragon", 1),
                ("The White Stone of Legend", 2),
                ("The White Stone of Ancients", 1),
                ("Sage with Eyes of Blue", 3),
                ("Dictator of D.", 2),
                ("Maiden of White", 1),
                ("Maiden with Eyes of Blue", 1),
                ("Effect Veiler", 2),
                ("Ash Blossom & Joyous Spring", 1),
                ("Nibiru, the Primal Being", 1),
                ("Chaos Form", 1),
                ("Ultimate Fusion", 2),
                ("The Melody of Awakening Dragon", 2),
                ("Trade-In", 3),
                ("Called by the Grave", 1),
                ("True Light", 1),
                ("The Ultimate Creature of Destruction", 1),
                ("Destined Rivals", 1),
                ("Infinite Impermanence", 1),
                ("Wishes for Eyes of Blue", 1),
                ("Dragon Shrine", 1),
                ("One for One", 1),
                ("Monster Reborn", 1),
            ]
        ),
        "extra": OrderedDict(
            [
                ("Indigo-Eyes Silver Dragon", 1),
                ("Spirit with Eyes of Blue", 1),
                ("Blue-Eyes Ultimate Dragon", 1),
                ("Neo Blue-Eyes Ultimate Dragon", 1),
                ("Blue-Eyes Twin Burst Dragon", 1),
                ("Blue-Eyes Tyrant Dragon", 1),
                ("Blue-Eyes Spirit Dragon", 1),
                ("Azure-Eyes Silver Dragon", 2),
                ("Hieratic Seal of the Heavenly Spheres", 1),
                ("Blue-Eyes Ultimate Spirit Dragon", 1),
            ]
        ),
    }
]


def normalizar_texto(texto):
    texto = unicodedata.normalize("NFKD", texto)
    texto = texto.encode("ascii", "ignore").decode("ascii")
    texto = re.sub(r"[^a-zA-Z0-9]+", " ", texto)
    return re.sub(r"\s+", " ", texto).strip().lower()


def tokens(texto):
    return set(normalizar_texto(texto).split())


def limpar_nome_arquivo(nome):
    nome = nome.replace("_", " ")
    nome = REGEX_CARACTERES_INVALIDOS.sub("", nome)
    nome = re.sub(r"\s+", " ", nome.strip())
    return nome.rstrip(" .") or "carta"


def limpar_nome_pasta(nome):
    nome = nome.replace("&", "and")
    nome = re.sub(r"[-_]+", " ", nome)
    nome = re.sub(r"[()]", "", nome)
    nome = REGEX_CARACTERES_INVALIDOS.sub("", nome)
    nome = re.sub(r"\s+", " ", nome.strip())
    return nome.rstrip(" .") or "deck"


def ler_deck_txt(caminho):
    cartas = OrderedDict()

    for linha in caminho.read_text(encoding="utf-8").splitlines():
        match = REGEX_LINHA_DECK.match(linha)
        if not match:
            continue

        quantidade = int(match.group(1))
        nome = match.group(2).strip()
        cartas[nome] = cartas.get(nome, 0) + quantidade

    return cartas


def listar_decks_disponiveis():
    if not PASTA_DECKS_TXT.exists():
        return []

    decks = []
    for pasta in sorted(PASTA_DECKS_TXT.iterdir(), key=lambda item: item.name.lower()):
        if pasta.is_dir() and (pasta / "deck.txt").exists():
            decks.append(pasta.name)

    return decks


def pontuar_nome_deck(consulta, candidato):
    consulta_norm = normalizar_texto(consulta)
    candidato_norm = normalizar_texto(candidato)

    if not consulta_norm or not candidato_norm:
        return 0

    if consulta_norm == candidato_norm:
        return 1000

    score = SequenceMatcher(None, consulta_norm, candidato_norm).ratio() * 100

    tokens_consulta = tokens(consulta)
    tokens_candidato = tokens(candidato)
    if tokens_consulta and tokens_candidato:
        intersecao = len(tokens_consulta & tokens_candidato)
        uniao = len(tokens_consulta | tokens_candidato)
        score += (intersecao / uniao) * 180

        if tokens_consulta <= tokens_candidato:
            score += 250

    if consulta_norm in candidato_norm:
        score += 200

    return score


def encontrar_deck(consulta):
    decks = listar_decks_disponiveis()
    if not decks:
        raise RuntimeError("Nenhum deck encontrado em 'Meus starter decks.txt'.")

    melhor = max(decks, key=lambda deck: pontuar_nome_deck(consulta, deck))
    melhor_score = pontuar_nome_deck(consulta, melhor)

    if melhor_score < 80:
        print("Nao consegui identificar o deck com seguranca.")
        print("Decks disponiveis:")
        for deck in decks:
            print(f"- {deck}")
        raise RuntimeError(f"Deck nao encontrado para a busca: {consulta}")

    return melhor


def ler_nome_da_descricao(caminho):
    texto = caminho.read_text(encoding="utf-8")
    for linha in texto.splitlines():
        if linha.startswith("Nome:"):
            return linha.split(":", 1)[1].strip()

    return None


def ler_tipo_da_descricao(caminho):
    texto = caminho.read_text(encoding="utf-8")
    for linha in texto.splitlines():
        if linha.startswith("Tipo:"):
            return linha.split(":", 1)[1].strip()

    return ""


def grupo_por_tipo(tipo):
    tipo_normalizado = normalizar_texto(tipo)
    partes = set(tipo_normalizado.split())

    if tipo_normalizado.startswith("spell") or tipo_normalizado.startswith("trap"):
        return "Magia-Armadilha"

    if partes & {"fusion", "synchro", "xyz", "link"}:
        return "Deck Adicional"

    return "Monstro"


def nome_base_de_arquivo(valor):
    return limpar_nome_arquivo(valor.replace("_", " "))


def chave_imagem_por_nome(caminho):
    match_imagem_antiga = REGEX_IMAGEM_ANTIGA.match(caminho.name)
    match_imagem_nova = REGEX_IMAGEM_NOVA.match(caminho.name)

    if match_imagem_antiga:
        return nome_base_de_arquivo(match_imagem_antiga.group(2))

    if match_imagem_nova:
        return nome_base_de_arquivo(match_imagem_nova.group(1))

    if re.search(r"\.(png|jpg|jpeg|webp)$", caminho.name, re.IGNORECASE):
        return nome_base_de_arquivo(caminho.stem)

    return None


def dados_descricao_por_nome(caminho):
    match_descricao_antiga = REGEX_DESCRICAO_ANTIGA.match(caminho.name)
    match_descricao_nova = REGEX_DESCRICAO_NOVA.match(caminho.name)

    if match_descricao_antiga:
        return match_descricao_antiga.group(1), nome_base_de_arquivo(match_descricao_antiga.group(2))

    if match_descricao_nova:
        return None, nome_base_de_arquivo(match_descricao_nova.group(1))

    if caminho.suffix.lower() == ".txt" and caminho.name.lower() not in ARQUIVOS_TXT_SUPORTE:
        return None, nome_base_de_arquivo(caminho.stem)

    return None, None


def mapear_arquivos_cartas(pasta_deck):
    imagens_por_slug = {}
    cartas = {}

    for caminho in pasta_deck.rglob("*"):
        if not caminho.is_file():
            continue

        chave_imagem = chave_imagem_por_nome(caminho)
        if chave_imagem:
            imagens_por_slug[chave_imagem] = caminho

    for caminho in pasta_deck.rglob("*"):
        if not caminho.is_file():
            continue

        grupo_arquivo, slug_arquivo = dados_descricao_por_nome(caminho)

        if not slug_arquivo:
            continue

        tipo = ler_tipo_da_descricao(caminho)
        grupo = grupo_arquivo or grupo_por_tipo(tipo)
        nome = ler_nome_da_descricao(caminho) or slug_arquivo
        slug = limpar_nome_arquivo(nome)

        cartas[nome] = {
            "grupo": grupo,
            "slug": slug,
            "descricao": caminho,
            "imagem": imagens_por_slug.get(slug) or imagens_por_slug.get(slug_arquivo),
            "tipo": tipo,
        }

    return cartas


def montar_pool(decks):
    pool = OrderedDict()
    ativos = {}

    for deck in decks:
        caminho_deck_txt = PASTA_DECKS_TXT / deck / "deck.txt"
        pasta_assets = PASTA_MEUS_DECKS / deck

        if not caminho_deck_txt.exists():
            raise FileNotFoundError(f"Arquivo nao encontrado: {caminho_deck_txt}")
        if not pasta_assets.exists():
            raise FileNotFoundError(f"Pasta nao encontrada: {pasta_assets}")

        assets = mapear_arquivos_cartas(pasta_assets)
        for nome, quantidade in ler_deck_txt(caminho_deck_txt).items():
            if nome not in pool:
                pool[nome] = 0
            pool[nome] += quantidade

        for nome, dados in assets.items():
            ativos.setdefault(nome, dados)

    return pool, ativos


def detectar_perfil(nomes_decks, pool):
    texto_busca = " ".join(nomes_decks) + " " + " ".join(pool.keys())
    texto_norm = normalizar_texto(texto_busca)

    for perfil in PERFIS:
        for alias in perfil["aliases"]:
            if normalizar_texto(alias) in texto_norm:
                return perfil

    return None


def chave_ordenacao(registro):
    return (
        GRUPOS_ORDEM.get(registro["grupo"], 99),
        registro["ordem"],
        normalizar_texto(registro["nome"]),
    )


def total_copias(itens):
    return sum(itens.values())


def descricao_texto_atualizada(caminho, quantidade):
    texto = caminho.read_text(encoding="utf-8")
    linhas = texto.splitlines()

    for indice, linha in enumerate(linhas):
        if linha.startswith("Quantidade no deck:"):
            linhas[indice] = f"Quantidade no deck: {quantidade}"
            break
    else:
        inserir_em = 1 if linhas and linhas[0].startswith("Nome:") else 0
        linhas.insert(inserir_em, f"Quantidade no deck: {quantidade}")

    return "\n".join(linhas) + "\n"


def criar_registros(itens, assets):
    registros = []

    for ordem, (nome, quantidade) in enumerate(itens.items()):
        dados = assets.get(nome)
        if not dados:
            raise RuntimeError(f"Descricao nao encontrada para a carta: {nome}")
        if not dados.get("imagem") or not dados["imagem"].exists():
            raise RuntimeError(f"Imagem nao encontrada para a carta: {nome}")

        registros.append(
            {
                "nome": nome,
                "quantidade": quantidade,
                "grupo": dados["grupo"],
                "slug": limpar_nome_arquivo(nome),
                "descricao": dados["descricao"],
                "imagem": dados["imagem"],
                "ordem": ordem,
            }
        )

    return sorted(registros, key=chave_ordenacao)


def recriar_pasta(caminho):
    caminho_resolvido = caminho.resolve()
    raiz_resolvida = PASTA_SAIDA.resolve()

    if raiz_resolvida != caminho_resolvido and raiz_resolvida not in caminho_resolvido.parents:
        raise RuntimeError(f"Tentativa de limpar pasta fora de '{PASTA_SAIDA}': {caminho_resolvido}")

    if caminho.exists():
        shutil.rmtree(caminho)

    caminho.mkdir(parents=True, exist_ok=True)


def escrever_lista_cartas(pasta, itens, nome_arquivo):
    linhas = [f"{quantidade}x {nome}" for nome, quantidade in itens.items()]
    (pasta / nome_arquivo).write_text("\n".join(linhas) + "\n", encoding="utf-8")


def salvar_pasta_deck(
    pasta,
    itens,
    assets,
    arquivo_lista,
    relatorio=None,
    manual=None,
):
    recriar_pasta(pasta)
    escrever_lista_cartas(pasta, itens, arquivo_lista)
    pasta_descricoes = pasta / PASTA_DESCRICOES
    pasta_imagens = pasta / PASTA_IMAGENS
    pasta_descricoes.mkdir(parents=True, exist_ok=True)
    pasta_imagens.mkdir(parents=True, exist_ok=True)

    registros = criar_registros(itens, assets)

    for registro in registros:
        nome_arquivo = f"{registro['slug']}.txt"
        (pasta_descricoes / nome_arquivo).write_text(
            descricao_texto_atualizada(registro["descricao"], registro["quantidade"]),
            encoding="utf-8",
        )

    for registro in registros:
        extensao = registro["imagem"].suffix.lower()
        nome_arquivo = f"{registro['slug']}{extensao}"
        shutil.copy2(registro["imagem"], pasta_imagens / nome_arquivo)

    if relatorio:
        (pasta / "relatorio montagem.txt").write_text(relatorio, encoding="utf-8")

    if manual:
        (pasta / "Como jogar e combos.txt").write_text(manual, encoding="utf-8")

    return registros


def e_carta_extra(nome, assets):
    return assets.get(nome, {}).get("grupo") == "Deck Adicional"


def e_token(nome, assets):
    tipo = assets.get(nome, {}).get("tipo", "")
    return normalizar_texto(nome) == "token" or "token" in normalizar_texto(tipo)


def aplicar_perfil(perfil, pool, assets):
    main = OrderedDict()
    extra = OrderedDict()

    for nome, desejado in perfil["main"].items():
        disponivel = min(pool.get(nome, 0), MAX_COPIAS)
        quantidade = min(disponivel, desejado)
        if quantidade > 0 and not e_carta_extra(nome, assets) and not e_token(nome, assets):
            main[nome] = quantidade

    for nome, desejado in perfil["extra"].items():
        disponivel = min(pool.get(nome, 0), MAX_COPIAS)
        quantidade = min(disponivel, desejado)
        if quantidade > 0 and e_carta_extra(nome, assets):
            extra[nome] = quantidade

    if total_copias(main) < MIN_MAIN_DECK:
        preencher_main_deck(main, pool, assets, perfil=perfil)

    ajustar_limite_main(main)

    if len(extra) < MAX_EXTRA_DECK:
        preencher_extra_deck(extra, pool, assets)

    return main, extra


def termos_do_tema(nomes_decks, pool):
    contador = Counter()
    for texto in list(nomes_decks) + list(pool.keys()):
        for token in tokens(texto):
            if token not in PALAVRAS_IGNORADAS and len(token) > 2:
                contador[token] += 1

    return {token for token, _ in contador.most_common(8)}


def pontuar_carta(nome, quantidade, assets, termos):
    dados = assets.get(nome, {})
    tipo = dados.get("tipo", "")
    texto = ""

    try:
        texto = dados.get("descricao", Path()).read_text(encoding="utf-8")
    except (OSError, TypeError):
        texto = ""

    nome_norm = normalizar_texto(nome)
    tipo_norm = normalizar_texto(tipo)
    texto_norm = normalizar_texto(texto)
    score = STAPLES.get(nome, 0)

    if any(termo in nome_norm.split() for termo in termos):
        score += 45

    if any(termo in texto_norm for termo in termos):
        score += 18

    if quantidade > 1:
        score += min(quantidade, MAX_COPIAS) * 6

    if any(palavra in texto_norm for palavra in ["add", "draw", "special summon", "send", "search"]):
        score += 26

    if any(palavra in texto_norm for palavra in ["negate", "banish", "destroy", "return"]):
        score += 20

    if "normal" in tipo_norm and "effect" not in tipo_norm and score < 60:
        score -= 18

    if "fusion" in tipo_norm or "synchro" in tipo_norm or "xyz" in tipo_norm or "link" in tipo_norm:
        score += 22

    return score


def copias_recomendadas(nome, disponivel, score, assets):
    disponivel = min(disponivel, MAX_COPIAS)
    texto = ""

    try:
        texto = assets[nome]["descricao"].read_text(encoding="utf-8")
    except (KeyError, OSError):
        texto = ""

    texto_norm = normalizar_texto(texto)

    if nome in STAPLES:
        return min(disponivel, 2 if STAPLES[nome] >= 80 else 1)

    if score >= 90:
        return min(disponivel, 3)

    if any(palavra in texto_norm for palavra in ["add", "draw", "special summon", "send"]):
        return min(disponivel, 3)

    if score >= 60:
        return min(disponivel, 2)

    return min(disponivel, 1)


def preencher_main_deck(main, pool, assets, perfil=None, nomes_decks=None):
    nomes_decks = nomes_decks or []
    termos = termos_do_tema(nomes_decks, pool)
    candidatos = []

    for nome, quantidade in pool.items():
        if nome in main or e_carta_extra(nome, assets) or e_token(nome, assets):
            continue

        score = pontuar_carta(nome, quantidade, assets, termos)
        candidatos.append((score, nome, quantidade))

    candidatos.sort(reverse=True)

    for score, nome, quantidade in candidatos:
        if total_copias(main) >= MIN_MAIN_DECK:
            break

        faltam = MIN_MAIN_DECK - total_copias(main)
        copias = min(copias_recomendadas(nome, quantidade, score, assets), faltam)
        if copias > 0:
            main[nome] = copias


def preencher_extra_deck(extra, pool, assets):
    candidatos = []

    for nome, quantidade in pool.items():
        if nome in extra or not e_carta_extra(nome, assets) or e_token(nome, assets):
            continue

        candidatos.append((pontuar_carta(nome, quantidade, assets, set()), nome, quantidade))

    candidatos.sort(reverse=True)

    for _, nome, quantidade in candidatos:
        if total_copias(extra) >= MAX_EXTRA_DECK:
            break

        faltam = MAX_EXTRA_DECK - total_copias(extra)
        copias = min(quantidade, MAX_COPIAS, faltam)
        if copias > 0:
            extra[nome] = copias


def ajustar_limite_main(main):
    while total_copias(main) > MAX_MAIN_DECK:
        ultimo_nome = next(reversed(main))
        main[ultimo_nome] -= 1
        if main[ultimo_nome] <= 0:
            del main[ultimo_nome]


def montar_heuristico(nomes_decks, pool, assets):
    main = OrderedDict()
    extra = OrderedDict()

    preencher_main_deck(main, pool, assets, nomes_decks=nomes_decks)
    preencher_extra_deck(extra, pool, assets)
    ajustar_limite_main(main)

    return main, extra


def calcular_sobras(pool, usado):
    sobras = OrderedDict()

    for nome, quantidade in pool.items():
        restante = quantidade - usado.get(nome, 0)
        if restante > 0:
            sobras[nome] = restante

    return sobras


def juntar_main_extra(main, extra):
    combinado = OrderedDict()
    for nome, quantidade in main.items():
        combinado[nome] = quantidade
    for nome, quantidade in extra.items():
        combinado[nome] = quantidade
    return combinado


def criar_relatorio(nomes_decks, perfil, main, extra, sobras):
    nome_perfil = perfil["id"] if perfil else "heuristica-generica"

    linhas = [
        "Relatorio de montagem",
        "",
        "Decks usados:",
        f"- {nomes_decks[0]}",
        f"- {nomes_decks[1]}",
        "",
        f"Estrategia usada: {nome_perfil}",
        f"Main Deck: {total_copias(main)} cartas",
        f"Deck Adicional: {total_copias(extra)} cartas",
        f"Sobras: {total_copias(sobras)} cartas",
        "",
        "Criterios:",
        "- respeitar as copias disponiveis nos dois decks de origem;",
        "- priorizar cartas do arquetipo principal;",
        "- priorizar buscadores, compras, invocadores e interrupcoes;",
        "- manter o Main Deck entre 40 e 60 cartas;",
        "- manter o Deck Adicional em ate 15 cartas;",
        "- nao incluir Tokens como cartas do Main Deck.",
        "",
        "Observacao sobre META:",
        "A montagem atual usa criterio local. A API oficial do YGOPRODeck ajuda com cartas, arquetipos, staples e banlist, mas nao ha um endpoint publico documentado para decklists competitivas prontas.",
    ]

    return "\n".join(linhas) + "\n"


def criar_manual_blue_eyes(nomes_decks, main, extra):
    linhas = [
        "# Como jogar e combos - Deck unificado Blue-Eyes",
        "",
        "## Ideia do deck",
        "",
        "Este deck foi montado juntando as melhores pecas dos dois decks Blue-Eyes informados. O objetivo e acelerar o acesso a \"Blue-Eyes White Dragon\", colocar Dragoes de Nivel 8 em campo ou no Cemiterio e transformar esses recursos em Fusoes, Sincros, Xyz ou Link do Deck Adicional.",
        "",
        f"Main Deck: {total_copias(main)} cartas",
        f"Deck Adicional: {total_copias(extra)} cartas",
        "",
        "## Plano principal",
        "",
        "1. Use buscadores como \"Sage with Eyes of Blue\" e \"The Melody of Awakening Dragon\" para encontrar as pecas certas.",
        "2. Coloque \"Blue-Eyes White Dragon\" na mao, no campo ou no Cemiterio.",
        "3. Use cartas de compra e descarte, como \"Trade-In\", para acelerar sem perder recurso.",
        "4. Termine com monstros grandes e interrupcoes, como \"Blue-Eyes Spirit Dragon\", \"True Light\", \"Infinite Impermanence\", \"Effect Veiler\" ou \"Ash Blossom & Joyous Spring\".",
        "5. Quando tiver abertura, use \"Ultimate Fusion\" para transformar seus Dragoes em monstros de Deck Adicional e pressionar o oponente.",
        "",
        "## Cartas mais importantes",
        "",
        "- \"Blue-Eyes White Dragon\": base do deck. Ele habilita varias cartas e serve como material para as melhores jogadas.",
        "- \"Sage with Eyes of Blue\": starter principal. Busca Tuners de LUZ de Nivel 1 e pode transformar um monstro em campo em um Blue-Eyes vindo do Deck.",
        "- \"The White Stone of Legend\": quando vai ao Cemiterio, adiciona \"Blue-Eyes White Dragon\" a mao.",
        "- \"The White Stone of Ancients\": prepara Invocacao Especial de um monstro Blue-Eyes no fim do turno.",
        "- \"Dictator of D.\": ajuda a enviar \"Blue-Eyes White Dragon\" para o Cemiterio e facilita presenca de campo.",
        "- \"The Melody of Awakening Dragon\": busca Dragoes grandes, principalmente \"Blue-Eyes Alternative White Dragon\" e monstros Ritual.",
        "- \"Trade-In\": compra 2 cartas descartando monstro de Nivel 8. E uma das melhores formas de destravar maos pesadas.",
        "- \"Ultimate Fusion\": faz as Fusoes Blue-Eyes e pode remover cartas do oponente quando usada no momento certo.",
        "- \"True Light\": mantem a pressao ao trazer \"Blue-Eyes White Dragon\" ou buscar cartas que o mencionam.",
        "- \"Blue-Eyes Spirit Dragon\": bom campo inicial contra decks que usam Cemiterio ou fazem varias Invocacoes simultaneas.",
        "",
        "## Como jogar indo primeiro",
        "",
        "O foco indo primeiro e montar um campo que atrapalhe o oponente. Busque \"Sage with Eyes of Blue\", prepare uma Pedra Branca no Cemiterio e tente terminar com pelo menos uma interrupcao.",
        "",
        "Boas formas de terminar o turno:",
        "",
        "- \"Blue-Eyes Spirit Dragon\" em campo.",
        "- \"True Light\" preparada.",
        "- \"Infinite Impermanence\", \"Effect Veiler\" ou \"Ash Blossom & Joyous Spring\" na mao.",
        "- \"The Ultimate Creature of Destruction\" ou \"Destined Rivals\" para proteger ou negar.",
        "",
        "## Como jogar indo segundo",
        "",
        "Indo segundo, procure quebrar o campo adversario e causar muito dano. \"Blue-Eyes Alternative White Dragon\" ajuda a remover monstros, \"Ultimate Fusion\" transforma recursos em ameacas maiores e os monstros grandes pressionam por batalha.",
        "",
        "Nao gaste todas as cartas de uma vez se o oponente ainda tiver muitas respostas. Primeiro force negacoes, depois use a carta mais importante.",
        "",
        "## Combos basicos",
        "",
        "### Combo 1 - Melody para abrir jogo",
        "",
        "1. Ative \"The Melody of Awakening Dragon\".",
        "2. Descarte uma carta que possa ser util no Cemiterio, como uma Pedra Branca ou um Blue-Eyes.",
        "3. Busque \"Blue-Eyes Alternative White Dragon\" e outro Dragao grande.",
        "4. Revele \"Blue-Eyes White Dragon\" para Invocar \"Blue-Eyes Alternative White Dragon\".",
        "5. Use o Alternative para remover uma carta ou como material para o Deck Adicional.",
        "",
        "### Combo 2 - Sage com Pedra Branca",
        "",
        "1. Invoque \"Sage with Eyes of Blue\".",
        "2. Busque \"The White Stone of Ancients\" ou \"The White Stone of Legend\".",
        "3. Envie a Pedra ao Cemiterio com uma carta de descarte, custo ou efeito.",
        "4. Se for \"The White Stone of Legend\", adicione \"Blue-Eyes White Dragon\" a mao.",
        "5. Se for \"The White Stone of Ancients\", prepare a Invocacao Especial no fim do turno.",
        "",
        "### Combo 3 - Trade-In transforma monstro grande em vantagem",
        "",
        "1. Tenha um monstro de Nivel 8 na mao.",
        "2. Ative \"Trade-In\".",
        "3. Descarte o monstro e compre 2 cartas.",
        "4. Depois tente reaproveitar o monstro descartado com efeitos de reviver ou cartas Blue-Eyes.",
        "",
        "### Combo 4 - Ultimate Fusion para finalizar",
        "",
        "1. Tenha \"Blue-Eyes White Dragon\" no campo ou Cemiterio.",
        "2. Ative \"Ultimate Fusion\" quando ja souber qual ameaca precisa responder.",
        "3. Invoque uma Fusão como \"Blue-Eyes Tyrant Dragon\", \"Blue-Eyes Twin Burst Dragon\" ou \"Neo Blue-Eyes Ultimate Dragon\".",
        "4. Use a Fusão para remover cartas, atacar forte ou fechar a partida.",
        "",
        "### Combo 5 - True Light mantendo recurso",
        "",
        "1. Prepare \"Blue-Eyes White Dragon\" no Cemiterio.",
        "2. Ative \"True Light\".",
        "3. Use a armadilha para trazer Blue-Eyes ou acessar uma carta que menciona ele.",
        "4. Combine com \"Destined Rivals\" para negar efeitos no campo do oponente.",
        "",
        "## Cuidados importantes",
        "",
        "- Nao coloque todos os Dragoes grandes em campo se nao for finalizar; guarde recurso para o turno seguinte.",
        "- \"True Light\" e forte, mas pode punir voce se sair do campo. Use com cuidado.",
        "- \"Blue-Eyes Chaos MAX Dragon\" e excelente para finalizar, mas precisa de \"Chaos Form\".",
        "- Use hand traps no ponto em que o oponente mais ganha vantagem: busca, compra, envio do Deck ou Invocacao chave.",
        "- Se a mao vier pesada demais, priorize \"Trade-In\" e cartas que descartam para transformar monstros grandes em novas cartas.",
    ]

    return "\n".join(linhas) + "\n"


def criar_manual_generico(nomes_decks, main, extra):
    cartas_principais = list(main.items())[:12]
    cartas_extra = list(extra.items())[:8]

    linhas = [
        f"# Como jogar e combos - Deck unificado",
        "",
        "## Ideia do deck",
        "",
        "Este deck foi montado automaticamente a partir dos dois decks escolhidos. A lista prioriza cartas do tema principal, cartas repetidas que parecem ser centrais, buscadores, compras, invocadores e interrupcoes.",
        "",
        f"Decks usados: {nomes_decks[0]} + {nomes_decks[1]}",
        f"Main Deck: {total_copias(main)} cartas",
        f"Deck Adicional: {total_copias(extra)} cartas",
        "",
        "## Cartas principais do Main Deck",
        "",
    ]

    for nome, quantidade in cartas_principais:
        linhas.append(f"- {quantidade}x {nome}")

    if cartas_extra:
        linhas.extend(["", "## Cartas principais do Deck Adicional", ""])
        for nome, quantidade in cartas_extra:
            linhas.append(f"- {quantidade}x {nome}")

    linhas.extend(
        [
            "",
            "## Como jogar",
            "",
            "1. Comece procurando as cartas que aparecem em maior quantidade, pois elas tendem a ser o motor do deck.",
            "2. Use buscadores e cartas de compra para chegar nas pecas principais.",
            "3. Guarde interrupcoes para jogadas que realmente geram vantagem para o oponente.",
            "4. Use o Deck Adicional quando isso transformar uma mao comum em pressao real ou remocao.",
            "5. Evite gastar todos os recursos no mesmo turno sem ter como continuar jogando depois.",
            "",
            "## Combos para testar",
            "",
            "- Starter + buscador: use uma carta inicial para buscar a peca que falta e montar campo.",
            "- Descarte + Cemiterio: se uma carta gera valor no Cemiterio, descarte ela como custo de uma carta de compra ou busca.",
            "- Monstro pequeno + Deck Adicional: transforme monstros menores em uma ameaca maior quando houver abertura.",
            "- Interrupcao + pressao: monte um campo que ataque bem e ainda tenha pelo menos uma resposta ao oponente.",
            "",
            "## Observacao",
            "",
            "Este manual e generico. Para deixar o guia mais competitivo, revise os combos depois de testar algumas partidas e ajuste as cartas que ficaram sobrando.",
        ]
    )

    return "\n".join(linhas) + "\n"


def criar_manual_jogo(nomes_decks, perfil, main, extra):
    if perfil and perfil["id"] == "blue-eyes":
        return criar_manual_blue_eyes(nomes_decks, main, extra)

    return criar_manual_generico(nomes_decks, main, extra)


def gerar_nome_saida(perfil, nomes_decks):
    if perfil:
        return perfil["nome_saida"]

    tokens_comuns = tokens(nomes_decks[0]) & tokens(nomes_decks[1])
    tokens_validos = [token for token in tokens_comuns if token not in PALAVRAS_IGNORADAS]

    if tokens_validos:
        return limpar_nome_pasta("Deck unificado " + " ".join(sorted(tokens_validos)))

    return limpar_nome_pasta(f"Deck unificado {nomes_decks[0]} + {nomes_decks[1]}")


def montar_deck(nome_deck_1, nome_deck_2):
    deck_1 = encontrar_deck(nome_deck_1)
    deck_2 = encontrar_deck(nome_deck_2)

    nomes_decks = [deck_1, deck_2]
    pool, assets = montar_pool(nomes_decks)
    perfil = detectar_perfil(nomes_decks, pool)

    if perfil:
        main, extra = aplicar_perfil(perfil, pool, assets)
    else:
        main, extra = montar_heuristico(nomes_decks, pool, assets)

    usado = juntar_main_extra(main, extra)
    sobras = calcular_sobras(pool, usado)
    novo_deck = juntar_main_extra(main, extra)

    nome_saida = gerar_nome_saida(perfil, nomes_decks)
    pasta_deck = PASTA_COMBOS / nome_saida
    pasta_sobras = PASTA_COMBOS / f"Sobras {nome_saida}"
    relatorio = criar_relatorio(nomes_decks, perfil, main, extra, sobras)
    manual = criar_manual_jogo(nomes_decks, perfil, main, extra)

    salvar_pasta_deck(
        pasta_deck,
        novo_deck,
        assets,
        arquivo_lista="Novo deck.txt",
        relatorio=relatorio,
        manual=manual,
    )
    salvar_pasta_deck(
        pasta_sobras,
        sobras,
        assets,
        arquivo_lista="Sobras.txt",
    )

    return {
        "deck_1": deck_1,
        "deck_2": deck_2,
        "perfil": perfil["id"] if perfil else "heuristica-generica",
        "pasta_deck": pasta_deck,
        "pasta_sobras": pasta_sobras,
        "main_total": total_copias(main),
        "extra_total": total_copias(extra),
        "sobras_total": total_copias(sobras),
        "novo_deck_unicas": len(novo_deck),
        "sobras_unicas": len(sobras),
    }


def imprimir_decks_disponiveis():
    print("Decks disponiveis:")
    for deck in listar_decks_disponiveis():
        print(f"- {deck}")
    print()


def main():
    if len(sys.argv) >= 3:
        entrada_1 = sys.argv[1]
        entrada_2 = sys.argv[2]
    else:
        imprimir_decks_disponiveis()
        entrada_1 = input("Qual o primeiro deck? ").strip()
        entrada_2 = input("Qual o segundo deck? ").strip()

    resultado = montar_deck(entrada_1, entrada_2)

    print()
    print("Deck montado com sucesso!")
    print(f"Primeiro deck: {resultado['deck_1']}")
    print(f"Segundo deck: {resultado['deck_2']}")
    print(f"Estrategia: {resultado['perfil']}")
    print(f"Novo deck: {resultado['pasta_deck']}")
    print(f"Sobras: {resultado['pasta_sobras']}")
    print(f"Main Deck: {resultado['main_total']} cartas")
    print(f"Deck Adicional: {resultado['extra_total']} cartas")
    print(f"Sobras: {resultado['sobras_total']} cartas")


if __name__ == "__main__":
    main()
