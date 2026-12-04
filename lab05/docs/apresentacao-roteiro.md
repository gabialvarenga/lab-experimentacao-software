# Lab05 — Roteiro da apresentação (rascunho)

Documento da Issue S03-08 (#313). Rascunho da apresentação de 10 minutos (enunciado, seção 8); a versão final e os ensaios são da F-02. Os números citados vêm do [resultados.md](resultados.md), do [impacto.md](impacto.md), do [software.md](software.md) e do [analise-piloto.md](analise-piloto.md); o texto de base é o [conclusoes.md](conclusoes.md).

## 1. Formato

**Demonstração do dashboard**, decidida pelo grupo em 03/12/2026: a apresentação percorre ao vivo as seções do dashboard publicado, <https://lab05-experimento.streamlit.app/>, que é também o documento do estudo. Não há slides: cada bloco do roteiro abre uma seção do dashboard e fala sobre o que está na tela.

**Quem fala.** Os nomes ficam para o grupo preencher na F-02. Cada pessoa apresenta cerca de 3 minutos, e cada bloco tem um **reserva**, que sabe explicá-lo, porque o professor pode pedir a qualquer integrante que explique qualquer parte (seção 8).

| Pessoa | Nome | Apresenta | É reserva de |
|---|---|---|---|
| Pessoa 1 | *a preencher* | Blocos 1, 2 e 9 | Blocos 3, 4 e 5 |
| Pessoa 2 | *a preencher* | Blocos 3, 4 e 5 | Blocos 6, 7 e 8 |
| Pessoa 3 | *a preencher* | Blocos 6, 7 e 8 | Blocos 1, 2 e 9 |

## 2. Antes de começar

- **Acordar o app** pelo menos 5 minutos antes: se ficou um tempo sem acesso, o Streamlit Community Cloud hiberna e a primeira visita leva alguns segundos.
- **Plano B sem internet:** `python -m lab05 app` (a partir de `lab05/`) sobe o mesmo dashboard localmente; se nem isso for possível, `dados/brutos/analise/figuras/apresentacao.html` abre direto no navegador, com as quatro figuras.
- Deixar o dashboard aberto no topo, em tela cheia, e com o índice das seções visível para navegar.
- Ter o [conclusoes.md](conclusoes.md) e o [ameacas-validade.md](ameacas-validade.md) abertos em outra aba, para perguntas.

## 3. Roteiro cronometrado

Total previsto: **9 min 30 s**, com 30 s de folga. Cada bloco diz a seção do dashboard que fica na tela.

| Bloco | Início | Tempo | Seção do dashboard | Quem fala | Reserva |
|---|---|---|---|---|---|
| 1. O software e a pergunta | 0:00 | 1:15 | 1 | Pessoa 1 | Pessoa 3 |
| 2. Como medimos | 1:15 | 1:15 | 2 | Pessoa 1 | Pessoa 3 |
| 3. Dados, escalas e testes | 2:30 | 0:45 | 3 | Pessoa 2 | Pessoa 1 |
| 4. Resultados das Q1, Q2 e Q4 | 3:15 | 1:30 | 4 | Pessoa 2 | Pessoa 1 |
| 5. A interação (Q3) | 4:45 | 0:45 | 5 | Pessoa 2 | Pessoa 1 |
| 6. Impacto e o que não se pode afirmar | 5:30 | 1:30 | 6 e 7 | Pessoa 3 | Pessoa 2 |
| 7. Categorias e ameaças | 7:00 | 1:00 | 9 (e 7) | Pessoa 3 | Pessoa 2 |
| 8. O que veio dos labs anteriores | 8:00 | 0:30 | 10 | Pessoa 3 | Pessoa 2 |
| 9. Conclusão e recomendação | 8:30 | 1:00 | 8 | Pessoa 1 | Pessoa 3 |
| Folga | 9:30 | 0:30 | — | — | — |

**Se passar do tempo** (caso de borda da issue): encurtar primeiro os blocos 2 e 3, que são de método, e o bloco 8. Não cortar os blocos 4, 6 e 9, que são resultados, impacto e conclusão.

### Bloco 1 — O software e a pergunta (0:00–1:15, seção 1)

- Comparamos o **Redis 8.10.3** e o **Valkey 9.1.3**. O Valkey nasceu em 2024, na Linux Foundation, como *fork* do Redis 7.2, depois que o Redis mudou de licença.
- **Os três critérios** (tabela da seção 1): real (servidores com site, documentação e imagem oficiais); em operação (versões estáveis de 26/10/2026, várias linhas mantidas); alto impacto (11,70 bilhões de *pulls* do Redis e 410,6 milhões do Valkey no Docker Hub; Redis em 1º no DB-Engines; ElastiCache for Valkey na AWS).
- **Pergunta principal:** migrar do Redis para o Valkey muda o desempenho de um cache? Quatro perguntas: vazão (Q1), latência de cauda p99 (Q2), se a diferença depende das *threads* de E/S (Q3) e memória (Q4).
- **Caminho:** rodar o software no ambiente do grupo (seção 2b do enunciado). Não estudamos o repositório, e sim os dois servidores em funcionamento.

### Bloco 2 — Como medimos (1:15–2:30, seção 2)

- **GQM:** objetivo no modelo de Basili (comparar desempenho e memória do ponto de vista de quem opera um cache), perguntas Q1 a Q4 e uma métrica para cada ([cenario.md](cenario.md)).
- **Desenho:** experimento fatorial 2 × 2 × 3 (servidor × 1 ou 4 *threads* de E/S × 3 cargas), em 40 blocos; dentro de cada bloco as 12 combinações rodam em ordem sorteada com semente 42, para que qualquer mudança lenta da máquina atinja todas por igual. 480 execuções, 7 h 27 min, numa noite.
- **Controle:** o mesmo cliente de carga (`memtier_benchmark`) para os dois, a mesma configuração, imagens oficiais fixadas por *digest*, servidor e cliente em CPUs separadas.
- **Ética:** tudo na máquina do grupo; nenhum teste de carga em sistema de terceiros.
- **Antes dos dados:** a expectativa e o plano de análise foram commitados antes da coleta, e a configuração foi congelada numa tag. O piloto (5 repetições) mostrou CV de 11,9% e fixou as 40 repetições por simulação de poder.

### Bloco 3 — Dados, escalas e testes (2:30–3:15, seção 3)

- A coleta saiu limpa: CV mediano da vazão de **0,9%** (contra 11,9% no piloto) e sem deriva entre blocos (G2).
- **Escalas:** as quatro métricas são de **razão** (têm zero absoluto), o que permite a **razão de medianas** Valkey ÷ Redis como medida de efeito.
- **Teste:** **Mann-Whitney**, escolhido no piloto pela regra do plano (o Shapiro-Wilk rejeitou a normalidade); o Welch, como sensibilidade, concordou nas 24 comparações. **Holm** corrige as 6 comparações de cada pergunta.

### Bloco 4 — Resultados das Q1, Q2 e Q4 (3:15–4:45, seção 4)

Mostrar o G3 e trocar a pergunta no seletor.

- **Q1, 1 *thread*:** o Valkey é **0,7% a 1,4% mais lento**. A diferença é estatisticamente real, mas **pequena demais**: o IC inteiro fica dentro de [0,95; 1,05], o limiar de 5% fixado antes da coleta. Significância não é relevância.
- **Q1, 4 *threads*:** o Valkey atende **61,5% a 63,2% mais operações por segundo**; as 40 execuções dele ficam acima de todas as 40 do Redis.
- **Q2:** com 1 *thread*, p99 **equivalente na prática**; com 4, p99 do Valkey **38% a 39% menor**.
- **Q4:** o Valkey usa **12,5% a 12,9% menos memória** (`used_memory`) para as mesmas 100.000 chaves, nas seis combinações.

### Bloco 5 — A interação (Q3) (4:45–5:30, seção 5)

- A diferença **depende das *threads***: de 1 para 4, o Valkey multiplica a vazão por cerca de **2,7** e o Redis por cerca de **1,6**.
- **R**, a razão das razões, fica entre **1,63 e 1,66** na vazão (1 seria "sem interação"); no p99, entre 0,60 e 0,61. Teste: ART-ANOVA no log, por carga, com Holm.
- O estudo mede a interação, **não a causa**. A explicação (o novo modelo de *threads* de E/S do Valkey) é hipótese.

### Bloco 6 — Impacto e o que não se pode afirmar (5:30–7:00, seções 6 e 7)

- **Impacto (seção 6):** numa carga de 6 milhões de operações por segundo, com nós de 4 vCPU da AWS, o Valkey com 4 *threads* pediria **15 a 17 nós a menos** e custaria **49% a 52% menos por mês**. Com 1 *thread*, pediria 0 a 1 nó a mais, e a economia de 19% a 20% viria só do preço do nó, 20% menor.
- **Não se pode afirmar (seção 7):** que uma empresa economizaria esses dólares (é um mínimo teórico, sem folga nem réplica); que a razão vale em produção (notebook com WSL2); que vale num serviço gerenciado (não sabemos como o provedor configura as *threads*); que vale para outras versões ou cargas.

### Bloco 7 — Categorias e ameaças (7:00–8:00, seção 9, com a 7 de apoio)

- **7 categorias (seção 9):** aplicada, explicativa, quantitativa, experimento controlado em laboratório, transversal, controle experimental limitado sobre a máquina, nível de evidência **intermediário** (um experimento controlado, sem replicação independente).
- **Ameaças, uma por tipo** ([ameacas-validade.md](ameacas-validade.md)):
  - **Conclusão (C4):** o p99 vem em degraus de 0,008 ms, perto de 1% do valor; por isso a conclusão com 1 *thread* no p99 é mais fraca.
  - **Interna (I4):** cada imagem roda com a configuração padrão dela; o resultado vale para "as imagens oficiais com esta configuração".
  - **Construto (K5):** a CPU do cliente de carga não foi verificada; se ele limitou o Valkey, a vantagem real é **maior**.
  - **Externa (E1):** uma máquina, notebook, Docker sobre WSL2, e não um servidor de produção.

### Bloco 8 — O que veio dos labs anteriores (8:00–8:30, seção 10)

- Do Lab04, os testes, o motor de simulação de poder e o dashboard; do Lab03, a estrutura e o CI; do Lab02, o desenho do experimento; do Lab01, o Kanban. Tudo copiado, e não importado, e nenhum dado.
- Novo no Lab05: Docker e o executor do *benchmark*, Holm, a análise pareada, a Q3 e o impacto.

### Bloco 9 — Conclusão e recomendação (8:30–9:30, seção 8)

- **Resposta:** depende das *threads* de E/S. Com 1, não muda na prática; com 4, muda muito; a memória é menor em qualquer caso. Vale para o ambiente do grupo.
- **Recomendação** (lista da seção 8): conferir com quantas *threads* o servidor roda; com as *threads* ligadas, testar o Valkey no próprio ambiente; com 1 *thread*, decidir por preço, licença e memória; num serviço gerenciado, conferir a configuração do provedor.
- Fechar com as duas perguntas do enunciado: **o estudo mostrou** que a vantagem do Valkey depende das *threads*; **para quem usa**, isso significa olhar a configuração antes de esperar ganho de desempenho.

## 4. Cobertura da seção 8 do enunciado

| Item da seção 8 | Bloco | Seção do dashboard |
|---|---|---|
| O software e por que é real, em operação e de alto impacto (com números) | 1 | 1 |
| A pergunta de pesquisa e o caminho escolhido | 1, 2 | 1, 2 |
| As 7 categorias, com justificativa | 7 | 9 |
| Conceitos da disciplina aplicados (GQM, escalas, hipóteses, Holm, poder, Goodhart) | 2, 3, 4 | 2, 3, 4 |
| O que foi reaproveitado dos labs anteriores | 8 | 10 |
| Resultados, com análise adequada ao tipo de dado e à escala | 3, 4, 5 | 3, 4, 5 |
| Ameaças à validade (dos 4 tipos) | 7 | 7 e 9 |
| Impacto para empresas ou usuários e o que não é possível afirmar | 6 | 6, 7 |

## 5. Perguntas prováveis do professor

Respostas de uma ou duas frases. **Todos os integrantes devem saber responder todas**, não só as do seu bloco.

| Pergunta | Resposta curta | Onde está |
|---|---|---|
| Por que Mann-Whitney e não o teste t? | A regra do plano, aplicada no piloto, rejeitou a normalidade dos resíduos (Shapiro-Wilk). O Welch, rodado como sensibilidade, concordou nas 24 comparações. | [analise-piloto.md](analise-piloto.md), seção 3 |
| Com 1 *thread* a diferença foi significativa. Por que dizem que não importa? | Significância não é relevância: o IC inteiro da razão fica dentro de [0,95; 1,05], abaixo do limiar de 5% que fixamos antes da coleta. | [resultados.md](resultados.md), seções 2 e 3 |
| Por que a correção de Holm? | São 6 comparações por pergunta; sem correção, a chance de um falso positivo na família cresce. | [plano-analise.md](plano-analise.md), seção 6 |
| Por que 40 repetições? | A simulação de poder com o piloto mostrou que detectar 5% pediria 250 a 300 repetições; 40 cabiam numa noite. A coleta saiu com muito menos ruído e detectou diferenças de 5% ou menos. | [analise-piloto.md](analise-piloto.md), seção 6; [resultados.md](resultados.md), seção 7 |
| Qual a escala das métricas e o que ela permite? | Razão (há zero absoluto e o dobro faz sentido), o que permite a razão de medianas e o logaritmo. | [plano-analise.md](plano-analise.md), seções 2 e 3 |
| O que é o R da Q3? | A razão das razões: o ganho do Valkey de 1 para 4 *threads* dividido pelo ganho do Redis. R = 1 seria sem interação; medimos 1,63 a 1,66. | [resultados.md](resultados.md), seção 6 |
| Por que o Valkey ganha tanto com *threads*? | Não sabemos: o estudo mede a interação, não a causa. A hipótese é o novo modelo de *threads* de E/S do Valkey 8. | [conclusoes.md](conclusoes.md), seção 7 |
| O cliente de carga não pode ter sido o gargalo? | Não verificamos a CPU dele na coleta (K5). Se foi, ele limitou o Valkey, e a vantagem real seria maior, não menor. | [ameacas-validade.md](ameacas-validade.md), K5 |
| Uma empresa economizaria esses 49%? | Não se pode afirmar: é um mínimo teórico, sem folga, réplica nem limite de memória, e parte vem só do preço do nó (20% menor na AWS). | [impacto.md](impacto.md), seção 6 |
| Por que não mediram na nuvem ou em produção? | Teste de carga em sistema de terceiros é proibido pelo enunciado, e montar um *cluster* próprio na nuvem teria custo e menos controle sobre o ambiente. O ambiente local dá controle; o preço é a validade externa limitada (E1, E3). | [ameacas-validade.md](ameacas-validade.md), seção 6 |
| Qual o nível de evidência? | Intermediário: um experimento controlado, com randomização, mas sem replicação independente. Vale como causa dentro do nosso ambiente. | [categorias.md](categorias.md), seção 8 |
| A métrica pode ser "jogada" (Goodhart)? | Medimos p99 e memória junto com a vazão, para não otimizar um número só. | [plano-analise.md](plano-analise.md), seção 8 |
| Como garantem que não ajustaram a análise aos dados? | A expectativa, o plano e os adendos foram commitados antes da coleta, e a configuração ficou congelada na tag `lab05-coleta-congelada`. | [categorias.md](categorias.md), seção 8.1 |
| O que reaproveitaram e o que é novo? | Código, método e processo dos Labs 01 a 04, nenhum dado; novo: Docker, executor, Holm, análise pareada, Q3 e impacto. | [reaproveitamento.md](reaproveitamento.md) |

## 6. Para a F-02 (ensaio e versão final)

- Preencher os nomes da seção 1 e confirmar quem é reserva de quem.
- Ensaiar ao menos duas vezes com cronômetro, navegando no dashboard publicado; ajustar os tempos da seção 3.
- Cada integrante explica, sem ler, um bloco que não é o seu.
- Na véspera, conferir que o app publicado está na versão da `main` e que o plano B local abre.

## 7. Histórico de versões

| Data | Versão | Mudança |
|---|---|---|
| 03/12/2026 | Rascunho | Primeira versão (S03-08): formato decidido (demonstração do dashboard), roteiro de 9 min 30 s, cobertura da seção 8 e perguntas prováveis; nomes a preencher |
