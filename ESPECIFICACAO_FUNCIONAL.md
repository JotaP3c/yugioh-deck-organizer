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
â”œâ”€â”€ baixar_cartas.py
â”œâ”€â”€ nome_deck.txt
â”œâ”€â”€ Meus starter decks.txt/
â”‚   â””â”€â”€ Nome do Deck/
â”‚       â””â”€â”€ deck.txt
â””â”€â”€ Meus starter decks - Guia/
    â”œâ”€â”€ cartas avulsas/
    â””â”€â”€ Nome do Deck/
        â”œâ”€â”€ descricoes
        â””â”€â”€ imagens
```

## 5. Fluxo Principal

Ao executar:

```bash
python baixar_cartas.py
```

O sistema deve:

1. criar as pastas base `Meus starter decks - Guia`, `Meus starter decks.txt` e `Meus starter decks - Guia/cartas avulsas`, caso nao existam;
2. ler os nomes de decks em `nome_deck.txt`;
3. para cada deck informado:
   - verificar se ja existe uma pasta organizada para o deck;
   - caso exista, pular o processamento;
   - caso nao exista, buscar o deck na Fandom;
   - localizar a pagina de lista de cartas;
   - interpretar as cartas e quantidades;
   - gerar `Meus starter decks.txt/Nome do Deck/deck.txt`;
   - buscar detalhes de cada carta;
   - salvar descricoes;
   - baixar imagens;
   - organizar os arquivos por ordem e tipo.

## 6. Arquivo deck.txt por Deck

Para cada deck encontrado, deve ser criado:

```txt
Meus starter decks.txt/Nome do Deck/deck.txt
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
Meus starter decks - Guia/Nome do Deck/
```

Dentro dela, devem ser gerados:

- uma subpasta `Descricoes` com um arquivo `.txt` de descricao para cada carta;
- uma subpasta `Imagens` com uma imagem para cada carta.

## 8. Padrao dos Arquivos

Os arquivos devem usar nomes simples, sem numeracao, sem prefixo `descricao`, sem prefixo `imagem`, sem underscores e sem tipo da carta no nome.

As descricoes devem ficar dentro da pasta `Descricoes` e usar apenas o nome da carta e extensao `.txt`:

```txt
Descricoes/Nome da Carta.txt
```

As imagens devem ficar dentro da pasta `Imagens` e usar apenas o nome da carta e a extensao da imagem:

```txt
Imagens/Nome da Carta.png
```

O tipo da carta deve continuar dentro do arquivo de descricao, no campo `Tipo:`.

Exemplo:

```txt
Descricoes/Blue-Eyes White Dragon.txt
Descricoes/True Light.txt
Descricoes/Blue-Eyes Ultimate Dragon.txt
Imagens/Blue-Eyes White Dragon.png
Imagens/True Light.png
Imagens/Blue-Eyes Ultimate Dragon.png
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
Meus starter decks - Guia/cartas avulsas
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

O sistema deve pular um deck quando ja existir uma pasta organizada correspondente dentro de `Meus starter decks - Guia`.

Uma pasta e considerada organizada quando possui arquivos com o padrao atual:

```txt
Descricoes/Nome da Carta.txt
Imagens/Nome da Carta.png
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

- fluxo para popular `cartas avulsas`;
- arquivo TXT especifico para cartas avulsas;
- importacao de CSV exportado por app de colecao;
- identificacao de cartas por imagem;
- relatorio de cartas repetidas;
- relatorio de cartas por deck;
- integracao com GitLab CI para validacao do script.

