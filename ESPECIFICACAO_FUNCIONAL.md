# Especificacao Funcional

## 1. Objetivo

Criar um script em Python capaz de gerar automaticamente uma biblioteca local de decks de Yu-Gi-Oh!, contendo listas de cartas, descricoes e imagens organizadas por deck.

O sistema deve permitir informar um ou mais nomes de decks, buscar a lista de cartas correspondente em uma fonte online, gerar arquivos locais e organizar os resultados em pastas.

## 2. Escopo Atual

Nesta versao, o sistema deve:

- ler um arquivo `nome_deck.txt`;
- aceitar um deck por linha;
- buscar o deck na Yu-Gi-Oh! Wiki/Fandom;
- localizar a lista oficial de cartas do produto;
- gerar um arquivo `deck.txt` para cada deck;
- buscar detalhes de cada carta;
- salvar a descricao de cada carta em `.txt`;
- baixar a imagem de cada carta;
- criar uma pasta individual para cada deck;
- manter uma pasta reservada para cartas avulsas.

## 3. Arquivos de Entrada

### 3.1 nome_deck.txt

Arquivo principal de entrada do usuario.

Cada linha deve conter o nome de um deck:

```txt
Blue-Eyes White Destiny
The Fallen & The Virtuous
saga of blue eyes white dragon
HERO Strike
```

Linhas vazias sao ignoradas.

Linhas iniciadas com `#` sao tratadas como comentario e tambem sao ignoradas.

## 4. Estrutura de Pastas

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
        ├── descricoes
        └── imagens
```

## 5. Fluxo Principal

Ao executar:

```bash
python baixar_cartas.py
```

O sistema deve:

1. criar as pastas base `Meu_deck`, `Decks - txt` e `Meu_deck/cartas-avulsas`, caso nao existam;
2. ler os nomes de decks em `nome_deck.txt`;
3. para cada deck informado:
   - verificar se ja existe uma pasta organizada para o deck;
   - caso exista, pular o processamento;
   - caso nao exista, buscar o deck na Fandom;
   - localizar a pagina de lista de cartas;
   - interpretar as cartas e quantidades;
   - gerar `Decks - txt/Nome do Deck/deck.txt`;
   - buscar detalhes de cada carta;
   - salvar descricoes;
   - baixar imagens;
   - organizar os arquivos por ordem e tipo.

## 6. Arquivo deck.txt por Deck

Para cada deck encontrado, deve ser criado:

```txt
Decks - txt/Nome do Deck/deck.txt
```

Formato esperado:

```txt
3x Blue-Eyes White Dragon
1x True Light
1x Blue-Eyes Ultimate Dragon
```

Esse arquivo representa a lista interpretada do deck.

## 7. Saida por Deck

Cada deck deve gerar uma pasta propria em:

```txt
Meu_deck/Nome do Deck/
```

Dentro dela, devem ser gerados:

- um arquivo `.txt` de descricao para cada carta;
- uma imagem para cada carta.

## 8. Ordem dos Arquivos

A ordem dos arquivos deve ser controlada por prefixo numerico.

Primeiro devem ser geradas todas as descricoes:

1. descricoes de monstros;
2. descricoes de magias e armadilhas;
3. descricoes de cartas do deck adicional.

Depois devem ser geradas todas as imagens:

1. imagens de monstros;
2. imagens de magias e armadilhas;
3. imagens de cartas do deck adicional.

Exemplo:

```txt
001 - descricao - Monstro - Blue-Eyes_White_Dragon.txt
018 - descricao - Magia-Armadilha - True_Light.txt
032 - descricao - Deck Adicional - Blue-Eyes_Ultimate_Dragon.txt
042 - imagem - Monstro - Blue-Eyes_White_Dragon.png
068 - imagem - Magia-Armadilha - True_Light.png
075 - imagem - Deck Adicional - Blue-Eyes_Ultimate_Dragon.png
```

## 9. Classificacao das Cartas

O sistema deve classificar as cartas em tres grupos:

- `Monstro`;
- `Magia-Armadilha`;
- `Deck Adicional`.

Regras atuais:

- cartas com `card_type` igual a `Spell` ou `Trap` entram como `Magia-Armadilha`;
- monstros com tipo `Fusion`, `Synchro`, `Xyz` ou `Link` entram como `Deck Adicional`;
- demais cartas de monstro entram como `Monstro`.

## 10. Pasta de Cartas Avulsas

O sistema deve criar a pasta:

```txt
Meu_deck/cartas-avulsas
```

Nesta versao, a pasta e apenas reservada.

Uso futuro previsto:

- armazenar cartas compradas em boosters;
- importar listas digitadas manualmente;
- importar listas exportadas por apps de scanner;
- futuramente reconhecer cartas por imagem/OCR.

## 11. Fonte de Dados

Fonte usada:

```txt
https://yugioh.fandom.com/api.php
```

Motivo:

A API do YGOPRODeck foi bloqueada pela rede corporativa durante os testes. A API da Fandom permaneceu acessivel e fornece:

- busca de decks;
- listas de cartas;
- detalhes das cartas;
- descricoes;
- URLs de imagens.

## 12. Tratamento de Erros

O sistema deve tratar:

- deck nao encontrado;
- lista de cartas nao encontrada;
- carta nao encontrada;
- imagem nao encontrada;
- erro de conexao;
- erro de timeout;
- erro de certificado SSL;
- resposta invalida da API.

Quando uma carta ou imagem falhar, o sistema deve informar o erro e continuar o processamento das proximas cartas.

## 13. Regras de Reprocessamento

O sistema deve pular um deck quando ja existir uma pasta organizada correspondente dentro de `Meu_deck`.

Uma pasta e considerada organizada quando possui arquivos com o padrao atual:

```txt
001 - descricao - ...
042 - imagem - ...
```

O arquivo `_deck_gerado.txt` nao deve ser criado e nao deve ser usado como criterio de controle.

## 14. Dependencias

Biblioteca externa:

```txt
requests
```

Instalacao:

```bash
pip install requests
```

Bibliotecas padrao usadas:

- `html`;
- `os`;
- `re`;
- `unicodedata`;
- `collections`.

## 15. Evolucoes Futuras

Possiveis proximas evolucoes:

- fluxo para popular `cartas-avulsas`;
- arquivo TXT especifico para cartas avulsas;
- importacao de CSV exportado por app de colecao;
- identificacao de cartas por imagem;
- relatorio de cartas repetidas;
- relatorio de cartas por deck;
- integracao com GitLab CI para validacao do script.
