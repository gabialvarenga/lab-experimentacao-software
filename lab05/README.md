# Lab05 — Benchmark controlado de dois servidores em memória

Experimento controlado que compara o **Redis 8.10.3** e o **Valkey 9.1.3** rodando nas mesmas condições (mesma máquina, mesma configuração, mesmo cliente de carga), medindo vazão (ops/s), latência (p50 e p99) e memória. O código reaproveita testes de hipótese e o motor de simulação do Lab04, copiados para este laboratório ([o que veio de cada lab](docs/reaproveitamento.md)).

> **Estado:** coleta completa feita e analisada; resultados em [docs/resultados.md](docs/resultados.md), impacto em [docs/impacto.md](docs/impacto.md) e conclusões em [docs/conclusoes.md](docs/conclusoes.md).

## Dashboard publicado

- **Dashboard interativo (Streamlit Community Cloud):** <https://lab05-experimento.streamlit.app/>. É o `lab05/streamlit_app.py`, publicado a partir da branch `main` (seção [Publicar o dashboard](#publicar-o-dashboard)). Se o app ficou um tempo sem acesso, ele hiberna: a primeira visita mostra um botão para acordá-lo e leva alguns segundos.
- **Plano B, sem internet:** a página `dados/brutos/analise/figuras/apresentacao.html` abre direto no navegador, com as quatro figuras.
- **Localmente:** `python -m lab05 app` (seção [Dashboard](#dashboard)).

## Integrantes

- Brenda Evers (1523565)
- Carlos José Gomes Batista Figueiredo (1507022)
- Gabriela Alvarenga Cardoso (1026227)

## GitHub Projects (Kanban)

Board do grupo: [Kanban](https://github.com/users/gabialvarenga/projects/9)

## Como executar

Requer Python 3.12. A partir da raiz do repositório:

```bash
python -m pip install -r lab05/requirements.txt
cd lab05
python -m lab05 --help
pytest
```

O caminho completo é `executar` → `validar` → `analisar`, cada um com as mesmas opções de coleta (`--piloto`, `--saida`, `--nome`). O dashboard (`app`, S02-09) só lê os CSVs gravados.

A semente global fica em `config.yaml` (`semente: 42`) e alimenta a ordem aleatorizada das execuções e as reamostragens.

### Comando único

A partir de `lab05/`, sem Docker e sem refazer a coleta:

```bash
python -m lab05
```

Regenera tudo o que vem depois da coleta, a partir do CSV versionado (`dados/brutos/execucoes.csv`), nesta ordem: `validar` (relatório de qualidade), `analisar` (testes, Q3, pareada e poder), `graficos` (figuras e `apresentacao.html`) e `impacto` (nós e custo). Mostra o tempo de cada etapa e para na primeira que falhar: uma coleta com erro de validação não é analisada. `python -m lab05 tudo` é o mesmo comando, e aceita `--piloto` e `--simulacoes` (por exemplo, `--simulacoes 200` para uma rodada rápida, com poder menos preciso).

**Tempo:** 334 s (cerca de 5,5 min) num clone limpo, em 02/12/2026, num notebook Intel Core i7-13620H com Windows 11 e Python 3.14: `validar` 0,5 s, `analisar` 333 s (quase tudo nas simulações de poder), `graficos` 1,2 s e `impacto` menos de 0,1 s. O CI roda o mesmo comando em ambiente limpo, com Python 3.12, a cada push e pull request (passo "Comando único" do workflow `lab05-testes`), e o tempo fica no log.

**Reprodutibilidade:** com a semente fixa, os CSVs regenerados em `dados/brutos/analise/` batem com os versionados. Para conferir:

```bash
python -m lab05.reprodutibilidade
```

Ele compara cada CSV com a versão do último commit: texto idêntico e números com tolerância relativa de 10⁻⁹. A tolerância existe porque os p da ANOVA de sensibilidade da Q3 (da ordem de 10⁻¹¹⁰ a 10⁻¹⁴³) mudam na 12ª casa significativa com a versão do numpy ou do statsmodels; no clone limpo de 02/12/2026, só essas colunas diferiram, e nenhuma além da 12ª casa. Os registros em Markdown (`registro-analise.md`, `qualidade-execucoes.md`) mudam na linha do ambiente, e as figuras HTML mudam nos identificadores internos do Plotly.

A coleta em si (`python -m lab05 executar`) fica de fora do comando único: ela precisa do Docker e de cerca de 7,5 horas de máquina preparada.

### Executar o benchmark

Requer o Docker (Docker Desktop com WSL2 no Windows) e a preparação da máquina do [protocolo](docs/protocolo-execucao.md), seção 2.2. A partir de `lab05/`:

```bash
python -m lab05 executar
```

Roda o plano inteiro do `config.yaml` (2 servidores × 2 níveis de `io_threads` × 3 cargas × 40 repetições = 480 execuções, cerca de 8 horas; o número de repetições foi fixado pelo piloto, ver [docs/analise-piloto.md](docs/analise-piloto.md)), em blocos por repetição e em ordem sorteada com a semente. Grava em `dados/brutos/`:

| Arquivo | Conteúdo |
|---|---|
| `execucoes.csv` | Uma linha por execução concluída: `execucao_id`, `ordem`, `servidor`, `versao`, `io_threads`, `carga`, `repeticao`, `ops_s`, `lat_p50_ms`, `lat_p99_ms`, `memoria_bytes`, `inicio`, `fim` |
| `falhas.csv` | Uma linha por tentativa que falhou (etapa e mensagem), sem valor inventado |
| `saidas/<execucao_id>.json` | Saída bruta do `memtier_benchmark` |
| `registro-<data>.md` | Ambiente (versões e digests das imagens, CPU, memória, SO, Docker, WSL, plano de energia) e resumo de cada sessão |

Se a coleta for interrompida (Ctrl+C, queda, suspensão), rodar o mesmo comando retoma de onde parou: o que está no CSV não roda de novo, e as execuções que falharam são tentadas outra vez. O executor recusa retomar se o config mudou (outra semente ou outro plano); nesse caso, use outra pasta de saída.

As opções trocam valores do config só naquela chamada, sem editar o arquivo. O exemplo versionado em `dados/brutos/exemplo/` (12 execuções, 1 repetição, medição de 5 s) foi gerado com:

```bash
python -m lab05 executar --repeticoes 1 --aquecimento 2 --medicao 5 --pausa 1 --saida dados/brutos/exemplo
```

### Coleta piloto e validação

O piloto (S01-08) usa o bloco `piloto` do `config.yaml` (5 repetições, 60 execuções, cerca de 1 hora) e grava `dados/piloto/piloto.csv` e `dados/piloto/registro-piloto.md`. **Não entra na análise final.**

```bash
python -m lab05 executar --piloto
python -m lab05 validar --piloto
```

O `validar` aceita as mesmas opções do `executar` (para descrever a mesma coleta) e grava `qualidade-<nome>.md` ao lado do CSV. Sai com código 1 se houver erro.

| Tipo | Regra |
|---|---|
| Erro | Colunas diferentes das congeladas, valor faltante ou não numérico, métrica ≤ 0, `lat_p99_ms` < `lat_p50_ms`, `fim` antes de `inicio` |
| Erro | Execução repetida, fora do plano ou diferente dele; execução do plano que falta no CSV (com a falha de `falhas.csv` ou como falha não registrada) |
| Erro | Versão do servidor diferente de `versao_esperada`; saída do cliente ausente ou com erros de conexão |
| Aviso | Coeficiente de variação acima de 10% numa combinação; falha que depois foi repetida com sucesso |

O relatório traz também o tempo total da coleta e, por combinação e métrica, n, mediana, IQR e CV.

### Análise

A análise (S01-09; Q3 e análise pareada na S02-01) segue o [plano de análise](docs/plano-analise.md) e roda sem Docker, sobre o CSV de uma coleta. Os parâmetros ficam no bloco `analise` do `config.yaml`, com as decisões fixadas no piloto: o teste principal de cada métrica (`teste_principal`) e o método da Q3 (`metodo_q3`).

```bash
python -m lab05 analisar --piloto
```

Grava em `<pasta da coleta>/analise/`:

| Arquivo | Conteúdo |
|---|---|
| `descritiva.csv` | Por combinação e métrica: n, média, desvio, quartis, IQR, CV e *outliers* contados (não removidos) |
| `teste-principal.csv` | Regra 5.1: Shapiro-Wilk e assimetria dos resíduos, o que a regra daria e o teste usado (`teste_usado`; `origem`: `config` ou `regra`) |
| `comparacoes.csv` | Valkey × Redis em cada uma das 6 combinações: Welch, Mann-Whitney, Holm no teste principal, g de Hedges, delta de Cliff, razão de medianas com IC por *bootstrap*, Levene e a situação da seção 6 |
| `repeticoes.csv` | Repetições necessárias para 5% com 80% de poder, por métrica, na variabilidade bruta e nas sensibilidades |
| `curva-poder.csv` e `diferenca-detectavel.csv` | Poder de cada comparação na grade de n e a menor diferença detectável nos n candidatos (`analise`: `independente` ou `pareada`) |
| `q3.csv` | Q3, por métrica (`ops_s`, `lat_p99_ms`) e carga: interação servidor × `io_threads` pela ART-ANOVA, razão das razões com IC por *bootstrap*, η² parcial, Holm entre as cargas e a ANOVA no log com o bloco como sensibilidade |
| `q3-curva-poder.csv` e `q3-diferenca-detectavel.csv` | Poder da interação da Q3 em cada carga e a menor razão das razões (R − 1) detectável com 80% de poder, com o σ de log da coleta (S02-07) |
| `pareada.csv` | Análise pareada por bloco (sensibilidade): Valkey ÷ Redis dentro de cada repetição, Wilcoxon pareado, Hodges-Lehmann com IC exato, Holm e a situação comparada à do teste principal; pares com execução refeita saem |
| `registro-analise.md` | Comando, parâmetros, hash do CSV de entrada, ambiente e as tabelas principais (determinístico) |

A saída da coleta completa está versionada em `dados/brutos/analise/`, e a interpretação das Q1 a Q4 (tabelas com Holm, situação de cada comparação, a interação da Q3, diferença detectável e expectativa × resultado) está em [docs/resultados.md](docs/resultados.md). As ameaças à validade (conclusão, interna, construto e externa, com mitigação e risco restante) estão em [docs/ameacas-validade.md](docs/ameacas-validade.md). Os números públicos de uso e de custo que embasam o impacto, com fonte e data de acesso, estão em [docs/impacto-fontes.md](docs/impacto-fontes.md) (S03-01).

O poder é estimado por simulação com o motor do Lab04 adaptado: amostras lognormais com o σ de log de cada combinação observado na coleta e Holm aplicado à família de 6 comparações em cada repetição simulada. A opção `--simulacoes` troca o número de simulações por ponto, para uma rodada rápida.

### Gráficos

Os gráficos (S02-05) leem o CSV da coleta e o `comparacoes.csv` do `analisar`, então o `analisar` precisa rodar antes. Eles são feitos em Plotly, em `lab05/graficos.py`, e o dashboard (S02-09) usa as mesmas funções.

```bash
python -m lab05 graficos            # coleta completa
python -m lab05 graficos --piloto
```

Grava em `<pasta da coleta>/analise/figuras/`:

| Arquivo | Conteúdo |
|---|---|
| `g1.html` | G1: distribuição de cada métrica por combinação (Redis e Valkey lado a lado, um painel por métrica) |
| `g2.html` | G2: deriva ao longo da coleta (valor ÷ mediana da combinação, por bloco, com a faixa de ±5%) |
| `g3.html` | G3: razão de medianas Valkey ÷ Redis com IC de 95% por *bootstrap* e faixa de [0,95; 1,05] |
| `g4.html` | G4: interação servidor × `io_threads` (Q3), medianas com 1 e 4 threads por carga, em escala log |
| `apresentacao.html` | Página única para apresentar: números de destaque, as quatro figuras e o texto "como ler" de cada uma. Embute o Plotly.js e abre sem internet |

### Dashboard

O dashboard interativo, em Streamlit, reúne o método, os resultados, o impacto e as conclusões numa página só (S02-09 e S03-07). É o rascunho do documento final do Lab05. A partir de `lab05/`:

```bash
python -m lab05 app                    # sobe o servidor e abre o navegador (http://localhost:8501)
python -m lab05 app --sem-abrir --porta 8600
python -m streamlit run lab05/app.py   # equivalente, sem o subcomando
```

Ctrl+C no terminal encerra o servidor. O app **só lê CSVs**: abrir a página nunca roda o *benchmark*, e não precisa do Docker. Ele lê `dados/brutos/execucoes.csv` e as tabelas de `dados/brutos/analise/` (`comparacoes.csv`, `q3.csv`, `q3-diferenca-detectavel.csv` e `impacto.csv`), então `executar`, `analisar` e `impacto` precisam ter rodado antes (o comando único faz os dois últimos). Se um arquivo falta, a seção que depende dele mostra um aviso com o comando que o gera, e as outras seguem funcionando.

| Seção | Conteúdo |
|---|---|
| 1. O software e a pergunta | Redis 8.10.3 × Valkey 9.1.3, os três critérios do enunciado com números, a pergunta principal e as perguntas Q1 a Q4 |
| 2. Como medimos | Ambiente, cliente de carga, cargas e desenho das execuções (blocos em ordem sorteada) |
| 3. Dados e deriva | Números de destaque da coleta, G1 (cada métrica por combinação, com escolha das métricas) e G2 (deriva) |
| 4. Resultados das Q1, Q2 e Q4 | G3 (razão Valkey ÷ Redis com IC) e tabela de cada pergunta, com seletor da pergunta |
| 5. A diferença depende das threads? (Q3) | G4, tabela da interação (R, IC, Holm) e a interação detectável |
| 6. O que isso significa para quem usa | Nós de cache e custo por mês com cada servidor, numa carga de 6 milhões de ops/s, e a memória por milhão de chaves ([impacto](docs/impacto.md)) |
| 7. O que não se pode afirmar | Os limites do impacto, cada um com o código da ameaça à validade |
| 8. Conclusões e recomendação | A resposta à pergunta principal e o que fazer com ela ([conclusões](docs/conclusoes.md)) |
| 9. Como o estudo se classifica | As 7 categorias de pesquisa ([categorias](docs/categorias.md)) |
| 10. O que veio dos labs anteriores | O que foi reaproveitado de cada lab e o que é novo ([reaproveitamento](docs/reaproveitamento.md)) |

O texto de cada seção que cita números os lê das tabelas (as frases do impacto e da resposta da seção 8 também), então acompanha a análise se ela for refeita. As seções 7, 9 e 10 e a recomendação resumem os documentos, com link para cada um. As figuras são as mesmas de `python -m lab05 graficos`. O comando desliga as estatísticas de uso do Streamlit (`--browser.gatherUsageStats false`).

### Publicar o dashboard

O dashboard é publicado no [Streamlit Community Cloud](https://share.streamlit.io), a partir da branch `main`, como no Lab04. O arquivo de entrada é `lab05/streamlit_app.py`: ele fica em `lab05/`, ao lado do `requirements.txt`, porque o Cloud procura as dependências na pasta do arquivo de entrada, e só roda o `lab05/app.py`. O app lê os CSVs versionados, então não precisa de segredo nem de Docker.

Passo a passo (uma vez, com a conta do Streamlit ligada ao GitHub de quem tem acesso ao repositório):

1. Em [share.streamlit.io](https://share.streamlit.io), **Create app** → *Deploy a public app from GitHub*.
2. Repositório `gabialvarenga/lab-experimentacao-software`, branch `main`, arquivo `lab05/streamlit_app.py`.
3. Em *Advanced settings*, Python **3.12**.
4. Publicar, conferir que as cinco seções abrem e colar o link no topo deste README e no topo do dashboard (`LINK_DASHBOARD` em `lab05/app.py`).

Publicado em 02/12/2026 em <https://lab05-experimento.streamlit.app/>, com as cinco seções abrindo sem erro. Cada merge na `main` atualiza o app sozinho.

### Impacto

```bash
python -m lab05 impacto            # coleta completa; precisa do comparacoes.csv do analisar
```

Traduz as razões de vazão e de memória em nós de cache, custo por mês e GB por milhão de chaves, com pior caso, caso central e melhor caso. Grava `impacto.csv` na pasta da análise, com os preços de `dados/impacto/precos.csv`. Os números, o cenário e **o que não se pode afirmar** estão em [docs/impacto.md](docs/impacto.md) (S03-02).

## Estrutura

```
lab05/
    README.md
    config.yaml            # semente global, plano de execuções e parâmetros do cliente de carga
    compose.yaml           # servidores e cliente de carga em contêineres                (S01-06)
    requirements.txt       # dependências Python
    pytest.ini             # pythonpath e pasta de testes
    streamlit_app.py       # arquivo de entrada no Streamlit Community Cloud; roda lab05/app.py (S03-06)
    lab05/                 # pacote Python; `python -m lab05` é o ponto de entrada
        __main__.py        # comando único (tudo) e os subcomandos de cada etapa         (S03-06)
        analise.py         # análise de uma coleta: tabelas, CSVs e registro             (S01-09)
        config.py          # leitura do config.yaml e criação do gerador (semente)
        ambiente.py        # registro do ambiente (versões, digests, CPU, SO, Docker)   (S01-07)
        executor.py        # plano de execuções, contêineres e cliente de carga         (S01-07)
        leitura.py         # parser da saída do cliente e do INFO do servidor (sem Docker) (S01-07)
        validacao.py       # conferência dos dados coletados e relatório de qualidade  (S01-08)
        descritiva.py      # mediana, IQR e coeficiente de variação (origem: Lab04)     (S01-09)
        testes.py          # Welch, Mann-Whitney, efeito, Holm, bootstrap (origem: Lab04) (S01-09)
        poder.py           # poder e repetições por simulação (origem: motor do Lab04)    (S01-09)
        q3.py              # Q3: interação servidor × io_threads, ART-ANOVA e ANOVA     (S02-01)
        pareada.py         # análise pareada por bloco: Wilcoxon e Hodges-Lehmann       (S02-01)
        graficos.py        # gráficos G1 a G4 e página de apresentação (Plotly)          (S02-05)
        app.py             # dashboard interativo em Streamlit (`python -m lab05 app`)    (S02-09)
        impacto.py         # nós de cache, custo por mês e memória por milhão de chaves  (S03-02)
        reprodutibilidade.py # confere os CSVs regenerados contra os versionados        (S03-06)
    tests/                 # pytest, um arquivo test_<módulo>.py por módulo
        dados/             # saídas reais gravadas (JSON do cliente, INFO dos servidores) para o parser
    dados/
        brutos/            # CSV do executor, uma linha por execução                   (S01-07)
            exemplo/       # execução de exemplo, pequena (12 execuções), versionada
        piloto/            # coleta piloto (S01-08): piloto.csv, registro e relatório de qualidade
        impacto/           # preços por nó-hora, com fonte e data                        (S03-02)
    docs/                  # protocolo, plano de análise e demais documentos
```

O CI do Lab05 fica em `.github/workflows/lab05-testes.yml`, na raiz do repositório, e roda os testes desta pasta a cada push e pull request.

Regras da estrutura:

| Regra | Motivo |
|---|---|
| O executor é o único módulo que usa Docker | Os demais rodam sem Docker, inclusive no CI, com as saídas gravadas do cliente de carga |
| O CI não depende de Docker nem de segredos | Qualquer push e pull request roda os testes |
| O código do Lab04 é copiado, com a origem no docstring, e nunca importado de `lab04/` | Cada laboratório roda sozinho |
| Semente única em `config.yaml` | Reprodutibilidade exigida pelo enunciado |
