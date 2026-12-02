# Lab05 — Classificação do estudo nas 7 categorias (versão final)

Classificação do Lab05 nas 7 categorias de pesquisa (natureza, objetivos, abordagem, procedimentos, tempo, controle e nível de evidência). A v1 foi escrita antes da coleta (S01-04). Esta versão, da Issue S03-03, revê cada categoria com o que o estudo **de fato fez**: a coleta, a análise ([resultados.md](resultados.md)), as ameaças à validade ([ameacas-validade.md](ameacas-validade.md)) e o impacto ([impacto.md](impacto.md)).

As categorias, os nomes das classes e as definições seguem a **Aula 8 (Planejamento de Experimentos), slides 5 a 12**, resumidas com palavras do grupo. O material da disciplina não está no repositório.

Siglas: GQM (*Goal, Question, Metric*); WSL2 (*Windows Subsystem for Linux 2*); ops/s (operações por segundo); p99 (percentil 99 da latência); CV (coeficiente de variação); IC (intervalo de confiança); ART (*Aligned Rank Transform*); RSS (*Resident Set Size*, memória vista pelo sistema operacional).

## 1. Resumo

| Categoria | Classificação | Mudou desde a v1? | Em uma frase |
|---|---|---|---|
| Natureza | Aplicada | Não | Apoia uma decisão real: migrar um cache do Redis para o Valkey |
| Objetivos | Explicativa | Não | Manipulou servidor e *threads* de E/S e mediu o efeito; não investigou o mecanismo |
| Abordagem | Quantitativa | Não | As respostas são numéricas e foram analisadas por testes estatísticos |
| Procedimentos | Experimental (experimento controlado em laboratório) | Classe igual; ganhou um apoio documental | Fatorial 2 × 2 × 3 em 40 blocos aleatorizados; fontes públicas só para o impacto |
| Tempo | Transversal | Não | Uma coleta de 7 h 27 min, numa noite, com duas versões fixas |
| Controle | Experimental, com controle limitado sobre a máquina | Passou a usar as classes da Aula 8; o julgamento é o mesmo | Manipulação, comparação e ordem aleatorizada; o piloto mostrou quanto a máquina pode atrapalhar |
| Nível de evidência | Intermediário: um experimento controlado, sem replicação independente | Passou a usar as faixas da Aula 8; agora com a diferença detectável e a força de cada afirmação | Boa evidência de causa dentro do ambiente do grupo; não vale como medida de produção |

O julgamento do grupo sobre o estudo não mudou. Mudaram a justificativa, que antes descrevia o que se planejava e agora descreve o que aconteceu, e o nome das classes de controle e de nível de evidência, alinhado à Aula 8.

## 2. Natureza: aplicada

**Definição (Aula 8).** A pesquisa básica busca ampliar o conhecimento teórico, sem aplicação imediata; a aplicada busca resolver um problema concreto, num contexto específico.

**Justificativa.** A pergunta principal é "migrar do Redis para o Valkey muda o desempenho de um cache?" ([cenario.md](cenario.md), seção 1). O estudo levou a resposta até a decisão: o [impacto.md](impacto.md) traduz as razões medidas em nós de cache e custo por mês, e diz o que não se pode afirmar. Não propõe uma teoria sobre servidores em memória.

**Revisão.** Continua aplicada: a coleta e o impacto não mudaram o propósito.

**O que mudaria.** Se o foco fosse entender o mecanismo interno que explica a diferença (por exemplo, o modelo de *threads* de cada servidor), a natureza passaria a ser básica.

## 3. Objetivos: explicativa

**Definição (Aula 8).** A exploratória trata de um tema pouco conhecido e gera hipóteses; a descritiva descreve características de um fenômeno ou população; a explicativa busca relações de causa e efeito.

**Justificativa.** O estudo manipulou dois fatores (servidor e `io_threads`), em três cargas, e mediu o efeito sobre `ops_s`, `lat_p99_ms` e `memoria_bytes`. A Q3 perguntou se o efeito de um fator depende do outro, e a resposta foi sim: a diferença de vazão entre os servidores fica abaixo de 5% com 1 *thread* e passa de 60% com 4 ([resultados.md](resultados.md), seções 3 e 6). Isso é identificar um fator que determina a diferença, e não só descrevê-la.

**Caso de borda: explicativa ou descritiva?** O estudo mede *quanto* os servidores diferem e *com que fator* a diferença aparece, mas não explica o *porquê* interno. A ideia de que o novo modelo de *threads* de E/S do Valkey é a causa continua uma hipótese ([cenario.md](cenario.md), seção 7). O grupo mantém **explicativa**, porque a manipulação dos fatores com ordem aleatorizada permite atribuir o efeito ao fator. Descritiva seria a escolha se o grupo só observasse servidores já em uso. O impacto em nós e dólares é uma projeção feita a partir dos resultados, e não explica nada a mais.

**O que mudaria.** Medir um servidor em produção, sem controle dos fatores, seria descritivo. Um estudo preliminar para descobrir quais métricas importam seria exploratório.

## 4. Abordagem: quantitativa

**Definição (Aula 8).** A qualitativa trata de significados e percepções, com dados textuais; a quantitativa usa medidas numéricas e estatística; a mista combina as duas de forma planejada.

**Justificativa.** As quatro respostas (`ops_s`, `lat_p50_ms`, `lat_p99_ms`, `memoria_bytes`) são de escala de razão ([plano-analise.md](plano-analise.md), seção 2). A análise usou descritiva com mediana e CV, Mann-Whitney como teste principal (Welch como sensibilidade), razão de medianas com IC por *bootstrap*, δ de Cliff e g de Hedges, correção de Holm, ART-ANOVA na Q3 e a análise pareada por bloco.

**Revisão.** Continua quantitativa. Os números públicos de uso e de custo ([impacto-fontes.md](impacto-fontes.md)) e os anúncios dos fornecedores também são números; nenhum relato ou percepção de usuário foi analisado.

**O que mudaria.** Entrevistar operadores sobre a experiência de migração seria qualitativo, e juntar as duas coisas tornaria o estudo misto.

## 5. Procedimentos: experimental (experimento controlado em laboratório)

**Definição (Aula 8).** Entre os procedimentos estão o bibliográfico, o documental (usa documentos que não foram produzidos para a pesquisa), o estudo de caso, o *survey* e o experimental (manipula variáveis e compara grupos).

**Justificativa.** O desenho executado é um fatorial de 2 servidores × 2 níveis de `io_threads` × 3 cargas, com 40 repetições, ou 480 execuções. Cada repetição é um bloco de tempo com as 12 combinações em ordem sorteada (semente 42). Na análise, cada carga é examinada em separado, e por isso o plano também a chama de bloco. Cada execução usou um contêiner novo, pré-carga das 100.000 chaves, aquecimento descartado e medição de 30 s ([protocolo-execucao.md](protocolo-execucao.md), seção 6). Tudo rodou no ambiente do grupo, e não em produção: é experimento de laboratório, não de campo. Não há participantes humanos, e a ética se resume a não testar sistemas de terceiros (planejamento, seção 3.2).

**Revisão.** O procedimento principal continua o experimento. A S03 acrescentou um **apoio documental**: preços, escala de uso e migrações vindos de fontes públicas. Ele serve para o impacto e o contexto, e **não responde às Q1 a Q4**, por isso não muda a classificação.

**O que mudaria.** Medir o Redis e o Valkey numa empresa real, sem manipular os fatores, seria um estudo de caso ou observacional. Responder às perguntas só com notas de versão e anúncios seria pesquisa documental.

## 6. Tempo: transversal

**Definição (Aula 8).** O estudo transversal coleta os dados num único momento, como uma fotografia; o longitudinal coleta em vários pontos no tempo e acompanha mudanças e evolução.

**Justificativa.** Os dados da análise vêm de **uma única coleta**, de 24/11/2026 às 23h24 a 25/11/2026 às 06h51 (7 h 27 min), com Redis 8.10.3 e Valkey 9.1.3 ([LEIA-ME da coleta](../dados/brutos/LEIA-ME.md)). O piloto, de 18/11, não entra na análise final.

**Caso de borda: uma noite com 40 blocos é transversal?** Sim. Há medições em muitos instantes, mas o estudo longitudinal se caracteriza por **acompanhar mudanças e evolução**, e isso não foi feito. Os 40 blocos são **repetições** espalhadas no tempo para que a deriva da máquina atinja todas as combinações por igual. O tempo não é variável de interesse: a deriva foi olhada como ameaça à validade interna (correlação de 0,02 entre a ordem e a vazão relativa), e não como fenômeno estudado. Ter um piloto e uma coleta em datas diferentes também não torna o estudo longitudinal, porque as duas datas não são comparadas para ver os servidores evoluírem.

**O que mudaria.** Repetir o experimento a cada versão estável durante um ano seria longitudinal. O resultado vale para as duas versões medidas, e os dois projetos evoluem em separado.

## 7. Controle: experimental, com controle limitado sobre a máquina

**Definição (Aula 8).** No experimental há manipulação da variável independente, grupos de controle e de tratamento e randomização; no quase-experimental há manipulação, mas sem randomização completa ou sem controle ideal; no não experimental (observacional) o pesquisador não manipula variáveis.

**Classificação: experimental.** Os três critérios, no nosso caso:

| Critério | No estudo |
|---|---|
| Manipulação da variável independente | O grupo escolhe o servidor e o número de *threads* de E/S de cada execução |
| Controle e tratamento | O Redis é a referência e o Valkey, a comparação; 1 *thread* é a referência para 4 |
| Randomização | Não há participantes. A unidade é a execução, e a ordem é sorteada dentro de cada um dos 40 blocos, que têm as 12 combinações |

A randomização aqui é a da ordem das execuções, que protege a validade interna. Máquina, versões e cargas foram escolhidas, e não sorteadas, o que limita a validade externa.

**Caso de borda: experimental ou quase-experimental?** A favor do quase-experimental pesa o "sem controle ideal": a máquina é um notebook com Windows e WSL2, que o grupo prepara, mas não controla. O grupo escolhe **experimental** porque a randomização é completa dentro dos blocos, e assim a instabilidade da máquina tende a atingir os dois servidores igualmente. Seria quase-experimental se cada servidor rodasse numa sessão separada, ou numa ordem não sorteada.

**Justificativa: o que foi controlado.** A v1 listava os controles como planejados. Todos foram confirmados, com as ressalvas indicadas:

| Controle | Como se sabe que valeu | Ressalva |
|---|---|---|
| Versões e imagens fixadas por *digest* | O [registro da coleta](../dados/brutos/registro-2026-11-24.md) traz os *digests*; a validação conferiu a versão nas 480 execuções | — |
| Mesma configuração nos dois servidores | Está no `compose.yaml`, com o SHA-256 no registro | A leitura da configuração no servidor em execução foi feita na S01-06, na máquina anterior (protocolo, seção 9.1) |
| Código e configuração congelados | Tag `lab05-coleta-congelada` (`d770186`), com `git status` limpo | — |
| Mesmo cliente e mesma carga | `memtier_benchmark` 2.6.1, 4 *threads* × 12 clientes (48 conexões), valores de 100 bytes, *pipeline* 1 | O uso de CPU do cliente não foi verificado |
| Servidor e cliente em núcleos separados | `cpuset` 0-3 e 4-7, em pares de núcleos físicos distintos | Não se controla se caem em núcleos de desempenho ou de eficiência |
| Estado inicial igual | Contêiner novo e pré-carga a cada execução, mais estrito que o `FLUSHALL` previsto | — |
| Ordem aleatorizada em blocos | Semente 42; posição média no bloco de 6,6 (Redis) e 6,4 (Valkey) | — |
| Preparação da máquina | Na tomada, modo "Melhor desempenho", nenhum outro contêiner, 10 minutos ociosa, ninguém usando | Frequência, temperatura e processos do Windows não foram medidos |

**O que a deriva ensinou.** O piloto, na mesma máquina, teve o bloco 2 cerca de 16% mais lento em todas as combinações, e uma primeira tentativa foi descartada porque havia contêineres de outro projeto ligados. A vazão relativa por bloco ia de 0,842 a 1,098, com CV mediano de 11,9%. Na coleta, depois dos ajustes de preparação, foi de 0,987 a 1,005, com CV mediano de 0,9%. **Isto mostra o limite do controle sobre a máquina:** o grupo não a controla, só a prepara. A preparação é a explicação mais provável da melhora, mas a coleta não mediu a causa. Por isso a classe vem com a ressalva: o controle é alto sobre as variáveis do estudo e limitado sobre a máquina.

A aleatorização em blocos é o que protege a comparação mesmo quando a máquina varia: no piloto, a deriva atingiu os dois servidores.

**O que mudaria.** Um servidor dedicado, com Linux nativo, frequência fixa e CPUs escolhidas núcleo a núcleo, aumentaria o controle. Medir em produção o reduziria a baixo.

## 8. Nível de evidência: intermediário

**Definição (Aula 8).** Os estudos produzem evidências com forças diferentes. **Forte:** revisões sistemáticas, metanálises e famílias de experimentos controlados replicados. **Intermediária:** estudos de caso robustos, quase-experimentos e *surveys* com boa amostragem. **Fraca:** relatos de experiência isolados, opiniões de especialistas e estudos descritivos sem grupo de comparação.

**Classificação: intermediário.** O estudo é **um** experimento controlado, sem replicação independente: um grupo, uma máquina, uma coleta.

- **Não é forte**, porque o nível forte pede uma família de experimentos replicados.
- **Não é fraco**, porque há grupo de comparação, manipulação dos fatores e ordem aleatorizada.
- O material não diz onde entra um experimento controlado isolado. **O grupo o coloca no nível intermediário.** A randomização sustenta uma conclusão de causa **dentro do ambiente do grupo**.

### 8.1 O que fortalece a evidência

- **Decisões antes dos dados.** Perguntas, testes, famílias de Holm, limiar de 5% e método da Q3 foram fixados no plano e nos adendos de 19/11 e 23/11, antes da coleta. Uma exceção: a simulação de poder da Q3 foi definida depois (ameaça C2).
- **Coleta completa.** 480 execuções, sem falhas e sem repetições.
- **Métodos que concordam.** O Welch concordou com o Mann-Whitney nas 24 comparações, a análise pareada em 23 das 24, e a ANOVA com bloco com a ART nas 6 linhas da Q3.
- **Mesmo sentido no piloto.** Com 4 *threads*, o piloto (5 repetições) já dava de 44% a 60% mais vazão ao Valkey, relevante nas três cargas, e um p99 de 31% a 38% menor, relevante em uma e inconclusivo em duas. A memória deu as mesmas razões (0,871 e 0,875). Isso é consistência, **não replicação**: mesmo grupo, mesma máquina e poucas repetições.

### 8.2 Diferença detectável

| Perguntas | Diferença detectável com n = 40 e 80% de poder | Observado |
|---|---|---|
| Q1, Q2 e Q4 | 5% ou menos (poder de cerca de 100% em 5%; a grade simulada começa em 5%). Bastariam 10 repetições na vazão e nas latências, e 5 na memória | 4 *threads*: vazão 62% a 63% maior e p99 38% a 39% menor no Valkey. 1 *thread*: vazão 0,7% a 1,4% menor. Memória: 12,5% a 12,9% menor |
| Q3 (interação) | 1,0% a 1,5% na vazão e 1,5% a 2,0% no p99 | R de 1,63 a 1,66 na vazão e de 0,60 a 0,61 no p99 |

O piloto previa só 14% na vazão, 13% no p50 e 16% no p99. A sensibilidade veio muito melhor que o previsto, e nenhuma comparação ficou inconclusiva por falta de repetições. Duas ressalvas: o poder foi calculado com a variabilidade da própria coleta, então descreve o que ela conseguia enxergar; e, no p99, os degraus de 0,008 ms do cliente limitam a precisão (C4).

**Sensibilidade não é validade externa.** Detectar 1% dentro deste ambiente não diz nada sobre outro ambiente.

### 8.3 Força de cada afirmação

Julgamento do grupo, olhando a diferença detectável e as ameaças. A escala desta tabela (alta, média) é a confiança em cada afirmação neste ambiente, e não as faixas de evidência da Aula 8:

| Afirmação | Força, neste ambiente | Por quê (ameaças) |
|---|---|---|
| Com 4 *threads*, o Valkey atende mais ops/s e tem p99 menor | **Alta** | Distribuições sem sobreposição, métodos concordam. Um cliente como gargalo aumentaria a diferença de vazão (K5) |
| A magnitude (62% a 63% de vazão; R de 1,63 a 1,66) | **Média** | Pode ser um valor mínimo (K5) e pode depender de como as CPUs caem nos núcleos (I4) |
| Com 1 *thread*, a vazão dos dois difere menos de 5% | **Alta** | IC inteiros dentro de [0,95; 1,05] |
| Com 1 *thread*, o p99 difere menos de 5% | **Média** | A diferença é da ordem da resolução do cliente (C4) |
| O Valkey usa cerca de 13% menos `used_memory` | **Alta** para `used_memory` | Nada se afirma sobre o RSS (K3) |
| A economia em nós e dólares | **Não é evidência experimental** | É um cálculo com hipóteses ([impacto.md](impacto.md)) |
| O mesmo vale em outra máquina, na nuvem, com outras versões ou cargas | **Sem evidência** | E1 a E4 e K2 |
| Por que o Valkey ganha mais com *threads* | **Sem evidência** | O mecanismo não foi investigado |

### 8.4 Limitações que reduzem o nível de evidência

| Limitação | Efeito na conclusão | Ameaça (risco restante) |
|---|---|---|
| Uma única máquina, notebook, com Docker sobre WSL2 | Valores absolutos não se transferem; nem a razão está garantida fora daqui | E1 (alto) |
| Servidor isolado, sem persistência, réplica ou *cluster*, em rede virtual | Nada se afirma sobre um cache em produção | E3 (alto) |
| Uso de CPU do cliente não verificado | A diferença de vazão com 4 *threads* pode ser maior que a medida | K5 (alto) |
| Carga sintética (100 bytes, 48 conexões, *pipeline* 1) e só dois níveis de *threads* | Não representa o tráfego de uma aplicação, nem outros níveis | K2, E4 (médio) |
| Duas versões fixas | O resultado pode mudar com outras versões | E2 (médio) |
| p99 derivado do histograma do cliente, em laço fechado e com degraus de 0,008 ms | Vale como comparação relativa | C4, K1 (médio) |
| `used_memory` no lugar do RSS | A memória vista pelo sistema pode diferir | K3 (médio) |
| Máquina preparada, mas não controlada | Um evento de fundo pode passar sem registro | I3, I4 (médio) |

As ameaças, com mitigação e evidência, estão em [ameacas-validade.md](ameacas-validade.md); o que não se pode afirmar sobre o impacto, em [impacto.md](impacto.md), seção 6.

**O que mudaria.** Repetir o experimento em outras máquinas, em Linux nativo, ou por outro grupo, e obter o mesmo padrão, aumentaria o nível de evidência. Medir a CPU do cliente resolveria a maior dúvida sobre a magnitude. Medir em produção daria evidência observacional, de maior validade externa e menor controle.

## 9. Histórico de versões

| Versão | Data | O que mudou e por quê |
|---|---|---|
| v1 | 17/11/2026 | Primeira classificação, antes da coleta (S01-04) |
| Final | 02/12/2026 | Revisão na S03-03, com a coleta, a análise, as ameaças e o impacto. **O julgamento sobre o estudo não mudou.** Conferência com a Aula 8: as definições passaram a ser as do material; o controle passou de "alto sobre as variáveis, limitado sobre a máquina" para a classe "experimental", com a mesma ressalva; o nível de evidência ganhou a faixa "intermediário". Entraram: a justificativa pelo que foi executado; o apoio documental nos procedimentos; o caso de borda do tempo; a confirmação dos controles e a lição da deriva do piloto; no nível de evidência, a diferença detectável, a força de cada afirmação e o risco restante de cada limitação. Corrigidos: 48 conexões (a v1 dizia 50 clientes), 40 repetições (dizia "30 ou mais"), contêiner novo no lugar da limpeza de chaves e a Issue das ameaças (S02-08, e não S02-07) |
