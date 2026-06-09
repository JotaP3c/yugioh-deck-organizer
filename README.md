# Yu-Gi-Oh! Deck Organizer

Projeto em Python para gerar e organizar decks de Yu-Gi-Oh! com:

- lista de cartas em `deck.txt`;
- descricoes das cartas em arquivos `.txt`;
- imagens das cartas;
- pasta individual por deck dentro de `Meus starter decks - Guia`;
- pasta para cartas avulsas;
- ferramenta para montar decks unificados a partir de dois decks existentes.

## Como Funciona

O usuario informa os nomes dos decks no arquivo:

```txt
nome_deck.txt
```

Cada linha representa um deck que deve ser buscado:

```txt
Blue-Eyes White Destiny
The Fallen & The Virtuous
saga of blue eyes white dragon
HERO Strike
```

Ao executar o script principal, ele:

1. le cada nome de deck;
2. busca o deck na API da Yu-Gi-Oh! Wiki/Fandom;
3. encontra a lista oficial de cartas do produto;
4. gera um `deck.txt` especifico para o deck;
5. busca os detalhes de cada carta;
6. salva as descricoes;
7. baixa as imagens;
8. organiza tudo em uma pasta com o nome do deck.

## Como Executar

Instale a dependencia:

```bash
pip install requests
```

Depois execute:

```bash
python baixar_cartas.py
```

## Estrutura do Projeto

```txt
yugioh-deck-images/
|- baixar_cartas.py
|- nome_deck.txt
|- Meus starter decks.txt/
|  |- Nome do Deck/
|     |- deck.txt
|     |- Como jogar e combos.txt
|- Meus starter decks - Guia/
|  |- cartas avulsas/
|  |- Nome do Deck/
|     |- Descricoes/
|     |  |- Nome da Carta.txt
|     |- Imagens/
|        |- Nome da Carta.png
|- Montar decks/
   |- montar_deck.py
   |- Combos/
      |- Deck unificado blue eyes/
      |- Sobras Deck unificado blue eyes/
```

## Padrao dos Arquivos

Dentro da pasta de cada deck, os arquivos seguem um padrao visual simples:

```txt
Descricoes/
|- Blue-Eyes White Dragon.txt
|- True Light.txt

Imagens/
|- Blue-Eyes White Dragon.png
|- True Light.png
```

Os nomes dos arquivos nao usam numeracao, prefixo `descricao`, prefixo `imagem`, underscores ou tipo da carta. As descricoes ficam primeiro na pasta `Descricoes`, e as imagens ficam depois na pasta `Imagens`. O tipo continua salvo dentro do arquivo de descricao, no campo `Tipo:`.

## Montar Decks

A pasta `Montar decks` contem um script para criar um deck unificado a partir de dois decks ja baixados:

```bash
python "Montar decks\montar_deck.py"
```

O script pergunta:

```txt
Qual o primeiro deck?
Qual o segundo deck?
```

Ele le os `deck.txt` dos dois decks, compara as cartas disponiveis, monta um novo deck entre 40 e 60 cartas no Main Deck, inclui o Deck Adicional quando existir, cria uma pasta para o novo deck e cria outra pasta com as sobras.

O deck montado tambem recebe:

- `Novo deck.txt`;
- `Como jogar e combos.txt`;
- `relatorio montagem.txt`.

A pasta de sobras recebe apenas `Sobras.txt` como lista das cartas que ficaram fora.

## Cartas Avulsas

A pasta:

```txt
Meus starter decks - Guia/cartas avulsas
```

foi criada para uma evolucao futura.

A ideia e permitir cadastrar cartas soltas compradas em boosters ou adquiridas separadamente, sem vinculo direto com um deck estrutural.

## Fonte dos Dados

O projeto usa a API da Yu-Gi-Oh! Wiki/Fandom:

```txt
https://yugioh.fandom.com/api.php
```

Essa fonte foi escolhida porque a API do YGOPRODeck estava bloqueada na rede corporativa usada nos testes.

## Observacoes Tecnicas

O script usa `verify=False` nas chamadas HTTP para funcionar em ambientes locais ou redes corporativas com certificado SSL interceptado/self-signed.

Isso e aceitavel para uso local/teste, mas nao e recomendado para ambientes produtivos.

## Status Atual

Funcionalidades implementadas:

- leitura de multiplos decks em `nome_deck.txt`;
- geracao de lista `deck.txt` por deck;
- criacao de pasta individual por deck;
- download de imagens;
- geracao de descricoes;
- organizacao com nomes simples para arquivos de descricao e imagem;
- geracao de manuais `Como jogar e combos.txt`;
- pasta `cartas avulsas`;
- montagem de deck unificado em `Montar decks`.

Funcionalidades futuras:

- popular cartas avulsas por arquivo TXT;
- importar cartas avulsas a partir de scanner/app externo;
- identificar cartas por imagem/OCR;
- melhorar a montagem de decks com fonte competitiva/meta;
- gerar relatorios de colecao.
