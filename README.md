# Yu-Gi-Oh! Deck Organizer

Projeto em Python para gerar pastas organizadas de decks de Yu-Gi-Oh! com:

- lista de cartas do deck em arquivo `deck.txt`;
- descricoes das cartas em arquivos `.txt`;
- imagens das cartas em arquivos de imagem;
- separacao por deck dentro da pasta `Meu_deck`;
- suporte inicial para uma pasta de cartas avulsas.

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

Ao executar o script, ele:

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
├── baixar_cartas.py
├── nome_deck.txt
├── Decks - txt/
│   └── Nome do Deck/
│       └── deck.txt
└── Meu_deck/
    ├── cartas-avulsas/
    └── Nome do Deck/
        ├── 001 - descricao - Monstro - Nome_da_Carta.txt
        ├── 002 - descricao - Magia-Armadilha - Nome_da_Carta.txt
        ├── 003 - descricao - Deck Adicional - Nome_da_Carta.txt
        ├── 004 - imagem - Monstro - Nome_da_Carta.png
        ├── 005 - imagem - Magia-Armadilha - Nome_da_Carta.png
        └── 006 - imagem - Deck Adicional - Nome_da_Carta.png
```

## Organizacao dos Arquivos do Deck

Dentro da pasta de cada deck, os arquivos sao ordenados por prefixo numerico:

1. primeiro as descricoes dos monstros;
2. depois as descricoes de magias e armadilhas;
3. depois as descricoes das cartas do deck adicional;
4. depois as imagens dos monstros;
5. depois as imagens de magias e armadilhas;
6. por fim as imagens das cartas do deck adicional.

Exemplo:

```txt
001 - descricao - Monstro - Blue-Eyes_White_Dragon.txt
018 - descricao - Magia-Armadilha - True_Light.txt
032 - descricao - Deck Adicional - Blue-Eyes_Ultimate_Dragon.txt
042 - imagem - Monstro - Blue-Eyes_White_Dragon.png
068 - imagem - Magia-Armadilha - True_Light.png
075 - imagem - Deck Adicional - Blue-Eyes_Ultimate_Dragon.png
```

## Cartas Avulsas

A pasta:

```txt
Meu_deck/cartas-avulsas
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
- organizacao por tipo de carta;
- pasta `cartas-avulsas` criada.

Funcionalidades futuras:

- popular cartas avulsas por arquivo TXT;
- importar cartas avulsas a partir de scanner/app externo;
- identificar cartas por imagem/OCR;
- gerar relatorios de colecao.
