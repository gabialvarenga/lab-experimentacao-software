# Lab05 — O que veio dos laboratórios anteriores e o que é novo

Documento da Issue S03-05 (#310). O enunciado sugere mostrar o que foi reaproveitado dos labs anteriores e o que foi feito de novo (seções 4 e 8). Este documento junta isso num só lugar, para o dashboard (S03-07) e a apresentação (S03-08).

**Regra seguida em todo o Lab05:** nenhum **dado** dos labs anteriores foi reaproveitado, só **código, método e processo**. O código veio **copiado, e não importado**: o `lab05/` não importa de `lab04/`, para cada laboratório rodar sozinho. Cada módulo copiado cita a origem no topo.

## 1. Como ler

| Tipo | Significado |
|---|---|
| **Código copiado** | Funções copiadas de outro lab, sem mudança de cálculo; a origem está citada no topo do arquivo do Lab05 |
| **Código adaptado** | Copiado e alterado para o Lab05; a mudança está descrita |
| **Estrutura** | O mesmo desenho de módulos ou funções, com conteúdo escrito para o Lab05 |
| **Ideia ou método** | Nenhum código copiado; a prática ou a decisão de desenho veio de outro lab |

## 2. Por laboratório

### 2.1 Lab01 — Repositórios populares do GitHub

| O que | Tipo | De onde | Onde no Lab05 | O que mudou |
|---|---|---|---|---|
| Kanban no GitHub Projects, com *snapshot* do quadro ao fim de cada sprint | Processo | [projeto 9](https://github.com/users/gabialvarenga/projects/9), criado no Lab01 | O mesmo quadro; `lab05/snapshots/` | Agora com dependências "bloqueada por" entre os cartões, inclusive entre sprints |
| Relatório de qualidade dos dados antes da análise | Ideia | `lab01/data/data-quality-report.md` | `lab05/lab05/validacao.py` gera `qualidade-*.md` | Deixou de ser descritivo: separa **erros** (a coleta não pode ser analisada) de **avisos** e confere a coleta contra o plano de execuções |
| Coleta automatizada, resiliente a falhas, com registro de execução | Ideia | Coleta pela API GraphQL do GitHub, `lab01/relatorio/metodologia-coleta.md` | `lab05/lab05/executor.py` e `ambiente.py` | A "coleta" agora é rodar o *benchmark*; uma falha vai para `falhas.csv` sem parar a coleta, e o registro guarda versões, *digests*, CPU, memória, Docker e WSL |

### 2.2 Lab02 — Assistentes de IA × codificação manual

| O que | Tipo | De onde | Onde no Lab05 | O que mudou |
|---|---|---|---|---|
| Desenho de experimento com tratamentos e variáveis dependentes e independentes | Método | `lab02/docs/01-desenho-experimento.md` | [cenario.md](cenario.md), [plano-analise.md](plano-analise.md) | Os sujeitos agora são execuções de software, e não pessoas; fatorial 2 × 2 × 3 (servidor × *threads* × carga) |
| Controle da ordem dos tratamentos | Método | Contrabalanceamento de ordem (*crossover within-subject*) do Lab02 | Ordem sorteada com semente dentro de cada bloco ([protocolo-execucao.md](protocolo-execucao.md)) | Trocou o contrabalanceamento por blocos aleatorizados: com 40 repetições e 12 combinações, sortear é mais simples e protege contra a deriva da máquina |
| GQM para ligar perguntas a métricas | Método | Seleção de métricas por RQ (GQM) do Lab02 | [cenario.md](cenario.md), seções 1 e 2 | Objetivo escrito no modelo de Basili |
| Ameaças à validade nos quatro tipos | Método | `lab02/docs/03-ameacas-validade.md` | [ameacas-validade.md](ameacas-validade.md) | Cada ameaça ganhou código (C1, I4, K5, E1...), evidência e risco restante, citados pelos outros documentos |

### 2.3 Lab03 — Métricas DORA de repositórios

| O que | Tipo | De onde | Onde no Lab05 | O que mudou |
|---|---|---|---|---|
| Estrutura do projeto: pacote Python, `tests/`, `dados/`, `docs/`, `config.yaml`, README de replicação | Estrutura | `lab03/` | `lab05/` | — |
| CI com `pytest` e cobertura mínima de 80% | Estrutura | `.github/workflows/lab03-testes.yml` | `.github/workflows/lab05-testes.yml` | Copiado do workflow do Lab04, que veio deste |
| Só um módulo fala com o mundo externo; o resto é testável sem ele | Ideia | `lab03/pipeline/cliente_http.py` (o único que faz HTTP) | `executor.py` é o único que comanda contêineres; `leitura.py` lê as saídas e roda sem Docker | O CI testa o *parser* com saídas reais gravadas em `tests/dados/`, sem Docker |
| Coleta que retoma de onde parou | Ideia | Cache e retomada do `cliente_http.py` | `executor.py` (`conferir_retomada`) | Retoma pelas execuções já gravadas no CSV; uma interrupção não repete execuções |
| Dicionário de dados | Método | `lab03/docs/dicionario-dados.md` | [dicionario-dados.md](dicionario-dados.md) | Acrescenta escala, unidade, origem (`memtier_benchmark` ou `INFO`) e medida direta ou derivada |
| Linguagem de métricas de operação | Ideia | Métricas DORA do Lab03 | [impacto.md](impacto.md) | O Lab05 não mede DORA; usa a mesma preocupação com o que a métrica significa para quem opera o sistema |

### 2.4 Lab04 — Testes de hipótese por dentro

| O que | Tipo | De onde | Onde no Lab05 | O que mudou |
|---|---|---|---|---|
| Leitura do `config.yaml` e gerador com semente | Código adaptado | `lab04/lab04/config.py` | `lab05/lab05/config.py` | Sem a parte do token do GitHub e da simulação |
| Mann-Whitney, Welch, g de Hedges, δ de Cliff, razão de medianas, versão vetorizada e magnitudes | Código copiado | `lab04/lab04/testes.py` | `lab05/lab05/testes.py` | Sem mudança de cálculo; saiu `tabela_dados_reais`. Novos no Lab05: Holm, IC por *bootstrap*, resíduos, regra de escolha do teste, situação e `comparar` |
| Resumo descritivo | Código adaptado | `lab04/lab04/descritiva.py` (`resumir`) | `lab05/lab05/descritiva.py` | Por combinação servidor × *threads* × carga |
| Motor de simulação de poder: intervalo de Wilson, gerador por célula, amostras lognormais, junção dos σ dos dois grupos | Código adaptado | `lab04/lab04/simulacao.py` e `gerador.py` | `lab05/lab05/poder.py` | O gerador aceita qualquer chave inteira; o efeito é uma razão de medianas; a simulação aplica Holm em famílias de 6 comparações. Também serve à Q3 (`q3.py`) |
| *Hash* SHA-256 com fins de linha normalizados | Código copiado | `lab04/lab04/simulacao.py` | `lab05/lab05/analise.py` (`sha256`) | — |
| Testes das funções copiadas | Código copiado | `lab04/tests/test_testes.py` e `test_simulacao.py` | `lab05/tests/test_testes.py` e `test_poder.py` | Os demais testes são novos |
| Dashboard Streamlit que só lê CSVs, com as figuras G1 a G4 | Estrutura | `lab04/app.py`, `lab04/lab04/interativo.py` e `graficos.py` | `lab05/lab05/app.py` e `graficos.py` | Mesmas funções de apoio (`carregar`, `topo`, seções, `g1` a `g4`), com figuras e textos do Lab05 e uma cor fixa por servidor |
| Expectativa escrita e mesclada antes de qualquer dado | Método | S01-03 do Lab04 | [cenario.md](cenario.md), seção 7, mesclado antes do piloto | Também os adendos do plano de análise, sempre antes da coleta que eles afetam |
| Planejamento por sprint e Issues criadas por script | Processo | `lab04/docs/planejamento.md` e `lab04/docs/issues-s0x/` | [planejamento.md](planejamento.md) e `lab05/docs/issues-s0x/` | O script passou a registrar as dependências entre Issues, inclusive de outra sprint |

## 3. O que é novo no Lab05

| O que | Onde | Por que não veio de um lab anterior |
|---|---|---|
| Ambiente Docker com os dois servidores, imagens fixadas por *digest* e CPUs separadas para servidor e cliente | `compose.yaml`, [protocolo-execucao.md](protocolo-execucao.md) | Nenhum lab anterior rodava o software estudado |
| Executor do *benchmark* com o `memtier_benchmark` e plano de execuções em blocos aleatorizados | `executor.py`, `leitura.py` | Idem |
| Validação da coleta contra o plano | `validacao.py` | O Lab01 tinha um relatório de qualidade, mas não um plano para conferir |
| Correção de Holm e IC da razão de medianas por *bootstrap* | `testes.py` | O Lab04 comparava um par de testes, sem várias comparações |
| Análise pareada por bloco (Wilcoxon e Hodges-Lehmann) | `pareada.py` | Nasceu da deriva entre blocos vista no piloto |
| Interação de dois fatores com ART-ANOVA e a razão das razões | `q3.py` | Nenhum lab anterior tinha dois fatores |
| Impacto em nós de cache e custo, com pior, central e melhor caso | `impacto.py`, [impacto.md](impacto.md) | O enunciado do Lab05 pede o impacto (seção 5) |
| Classificação nas 7 categorias de pesquisa | [categorias.md](categorias.md) | Pedida pelo Lab05 (seção 3) |

## 4. O que foi preciso mudar no que veio de fora

O Lab04 comparava dois **grupos** (com e sem bot); o Lab05 compara dois **servidores** em 6 combinações de *threads* e carga, e isso pediu três mudanças no código copiado. Primeiro, a convenção de lado: em `testes.py`, `a` é sempre o Valkey e `b` o Redis, para toda razão e todo tamanho de efeito ler como "Valkey em relação ao Redis". Segundo, as várias comparações: o Lab04 não precisava de Holm, e o Lab05 aplica Holm dentro de cada pergunta, também dentro da simulação de poder. Terceiro, o efeito: no Lab04 o efeito simulado era um deslocamento δ dentro de uma grade de cenários; no Lab05 ele é expresso diretamente como razão de medianas, que é a medida de relevância do plano.

Do Lab02 veio o desenho, mas não a forma de controlar a ordem: o contrabalanceamento funcionava com 3 pessoas e 6 *katas*, e virou sorteio em blocos com 480 execuções. Do Lab03 vieram as ideias de isolar o acesso ao mundo externo e de retomar a coleta; o código não foi copiado, porque lá o mundo externo era a API do GitHub e aqui são contêineres.

## 5. Histórico de versões

| Data | Versão | Mudança |
|---|---|---|
| 02/12/2026 | 1 | Primeira versão (S03-05) |
