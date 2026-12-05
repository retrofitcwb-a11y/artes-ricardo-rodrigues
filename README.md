# Artes — Ricardo Rodrigues

Sistema de artes do Ricardo Rodrigues, sem custo: sem Canva, sem créditos de IA.
Tudo aqui é texto + HTML + CSS. A imagem final é gerada na máquina com o
navegador headless (Chromium), em PNG 1080×1440 (formato 4:5 do Instagram).

> **Status do envio ao GitHub (5 dez 2026): FUNCIONANDO ✅**
> Repositório: https://github.com/retrofitcwb-a11y/artes-ricardo-rodrigues
> O app Meta Muse AI foi reinstalado com permissão de Conteúdo (leitura e
> escrita) e o repositório foi criado pelo Ricardo. README, posts.json,
> generate.py/sh e os 4 templates já foram enviados. Criar repositório novo
> pelo Muse continua bloqueado pelo GitHub (403) — repositório novo precisa
> ser criado à mão no github.com.
>
> **Autonomia:** o workflow `.github/workflows/gerar-artes.yml` roda no
> GitHub Actions a cada mudança em `posts.json`, `generate.py` ou
> `templates/` — gera os 21 PNGs do Lote 1 com Pillow e commita em
> `output/` sozinho. Para mudar um texto, basta editar o `posts.json`
> direto no GitHub; as artes se regeneram sem precisar da Star nem do
> Canva.

## Identidade

- Nome: **RICARDO RODRIGUES**
- Título: Arquiteto de Ecossistemas Territoriais
- Posicionamento: Pessoas. Cultura. Desenvolvimento.
- Frase: Compreender para transformar. Criar para desenvolver.
- Tom: Comunicação Construtiva e Desenvolvimento de Proximidade — valorizar
  antes de criticar, ensinar sem diminuir, inspirar sem iludir, conectar em
  vez de dividir, construir em vez de reclamar. Humor leve, com as pessoas,
  nunca contra elas. Nada de culpa, medo ou diminuição.

## Modelos (`templates/`)

| Modelo | Pilar | Cores |
|---|---|---|
| `empreendedorismo.html` | Empreendedorismo (50%) | vermelho, preto e amarelo |
| `psicanalise.html` | Psicanálise do Cotidiano (30%) | roxo, preto e creme |
| `cultura.html` | Cultura e território (20%) | roxo, laranja, azul e amarelo |
| `arte-padrao.html` | Arte padrão com o nome | preto, amarelo e roxo |

Cada modelo é um HTML de 1080×1440 com marcadores `{{titulo}}`,
`{{subtitulo}}`, `{{cta}}`, `{{pilar}}`, `{{dia}}` e `{{horario}}`.

## Posts (`posts.json`)

Os 21 posts do Lote 1 (dias 1 a 7, 3 por dia), com título, pilar, horário,
gancho, humor leve e CTA. Linguagem construtiva, sem inventar fatos sobre o
Ricardo. Para mudar um texto, edite só o `posts.json` — não precisa mexer
no HTML.

Publicação atual (aprovada pelo Ricardo): 1 post por dia, às 19h (pico de
audiência 18h–21h), para testar o que funciona. As 21 peças do Lote 1 duram
21 dias nesse ritmo, na ordem do `posts.json`.

## Como gerar as imagens

Pré-requisito: Python 3 + Pillow, já instalados na máquina. Não usa
internet, não usa IA, não custa nada.

> Nota técnica: o plano inicial era renderizar os templates HTML com o
> Chromium headless, mas nesta máquina o Chromium do sistema está bloqueado
> pela política da VM ("Hatch WebGL domain policy is required for browser
> startup") e não abre nem com `--disable-webgl`. Por isso o `generate.py`
> renderiza o mesmo layout com Pillow — mesmos textos, cores e medidas
> 1080×1440. Os templates HTML continuam sendo a referência visual do
> sistema; se o Chromium voltar a abrir, basta trocar a renderização.

```bash
# Arte padrão com o nome
python3 generate.py --arte-padrao

# Um post específico (ex.: dia 1, 08h)
python3 generate.py --post dia1-08h

# Todos os 21 posts do Lote 1
python3 generate.py --all
```

Ou, mais simples:

```bash
./generate.sh
```

As imagens saem em `output/`, em PNG 1080×1440, prontas para o Instagram.
Confira a imagem antes de publicar — nada aqui publica sozinho.

## Estrutura

```
artes/
├── README.md
├── posts.json            # os 21 posts do Lote 1
├── generate.py           # renderiza HTML -> PNG com Chromium headless
├── generate.sh           # atalho: gera a arte padrão + todos os posts
├── templates/
│   ├── empreendedorismo.html
│   ├── psicanalise.html
│   ├── cultura.html
│   └── arte-padrao.html
└── output/               # PNGs gerados (1080×1440)
    ├── arte-padrao.png
    └── dia1-08h.png
```
