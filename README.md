# Faery: Legends of Avalon — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/Faery-PTBR/releases/latest)** (`Faery_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o `FaerySteam.exe` na pasta do jogo).
3. Abra o jogo pela Steam com o idioma em **inglês** (Propriedades > Idioma): o português ocupa o lugar do inglês.

Durante a instalação é preciso ter cerca de 650 MB livres no disco do jogo. Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos). Mais detalhes no [LEIAME](instalador/LEIAME.txt).

## Sobre a tradução

Tradução completa para português do Brasil, feita a partir do **francês**, o idioma original do jogo (o inglês serviu só de apoio). Quem joga com uma fada (personagem feminina) vê as falas no feminino.

- Menus, opções, controles, pausa, criação de personagem e créditos
- Todas as falas e escolhas das conversas, nos quatro mundos
- Missões, diário (Caderno), Minha História, habilidades, itens, mapas e dicas das telas de carregamento
- Imagens com texto, com as letras do próprio jogo: a tela "Carregando..." e as letras do cata-vento de Avalon (L S O N)

Continuam no original: o logotipo do jogo e os logotipos da abertura.

### Correção do travamento ao abrir

O jogo original fecha sozinho ao abrir em processadores com 10 ou mais threads (o erro aparece como sendo do `steam.dll`). O instalador corrige isso trocando 1 byte do `FaerySteam.exe` (posição `0x1745FC`, `03` → `08`), a mesma correção divulgada na comunidade da Steam. Ele só mexe no executável se for o original da Steam, guarda o original e devolve na desinstalação. Se faltar o `PhysXLoader.dll`, ele copia as DLLs do PhysX da pasta da NVIDIA para a pasta do jogo.

![Amostra da tradução no jogo](docs/amostra.jpg)

![Tela "Carregando...": original e tradução](docs/comparacao/splash_loading_text.jpg)

![Cata-vento de Avalon: original e tradução](docs/comparacao/bac01_girouette_diff.jpg)

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

| Pasta | Conteúdo |
|---|---|
| `traducao/` | `pt.tsv` (a tradução: `id` e português, com as variantes femininas `_f`/`_F`) e `original_en_fr.tsv` (inglês e francês originais) |
| `imagens/` | Texturas com texto: `original/` e `pt/` (PNG) |
| `docs/` | Amostra no jogo, comparações original x tradução e o glossário de nomes |
| `ferramentas/` | Scripts Python (extração e gravação dos textos `.loc`, leitura de texturas PSSG, criação das imagens, patch do `datapco.spk`, montagem e teste do instalador) |
| `instalador/` | Script do Inno Setup, LEIAME e imagens do instalador |

Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como gerar a tradução a partir do código

Requer Python 3.12 com Pillow, 7-Zip e o jogo instalado com os arquivos originais (cópias em `backup/`).

1. Extraia com o 7-Zip o `packs/loc_eng.spk` (textos `.loc`, UTF-16) em `extraido/loc_eng` e os diálogos do `packs/data.spk`. `python ferramentas/extrai.py` junta o inglês, o francês e a árvore das conversas em `extraido/mestre.json`.
2. `python ferramentas/monta.py` grava a tradução (`texto/pt/*.json`, a mesma de `traducao/pt.tsv`) nos `.loc`. Depois, refaça o `loc_eng.spk` com `7z a -t7z -mx0`.
3. `python ferramentas/splash_pt.py` e `python ferramentas/girouette.py` geram as imagens (ou use as de `imagens/pt/`). Atualize o `datapco.spk` com `7z u -mx0`.
4. `python ferramentas/fazpatch.py backup/datapco.spk build/datapco.spk build/datapco.fpt` (e o inverso) e `python ferramentas/monta_instalador.py`. Compile `instalador/Faery_PTBR.iss` no Inno Setup 6. `ferramentas/testa.sh` testa instalar, reinstalar e desinstalar numa cópia do jogo.

Para voltar ao original, desinstale ou use "Verificar integridade dos arquivos" na Steam.

## Aviso

Tradução feita por fã, gratuita e sem vínculo com as empresas detentoras do jogo.
Os direitos do jogo, dos textos originais e das imagens originais pertencem à Spiders e à Focus Home Interactive (Focus Entertainment).
Este repositório não contém o jogo: é preciso ter a versão Steam original.
