# Lab05 — Conclusões e limitações

Documento da Issue S03-04 (#309). Responde às duas perguntas da seção 1 do enunciado, à pergunta principal do GQM e às perguntas Q1 a Q4, e resume as limitações. Cada conclusão aponta para o documento que a sustenta; os números vêm de lá, sem cálculo novo:

- [resultados.md](resultados.md): testes, efeitos e expectativa × resultado (S02-06 e S02-07);
- [impacto.md](impacto.md): nós de cache, custo e o que não se pode afirmar (S03-02);
- [categorias.md](categorias.md): as 7 categorias e a força de cada afirmação (S03-03);
- [ameacas-validade.md](ameacas-validade.md): as ameaças, com mitigação e risco restante (S02-08).

O texto é a base das seções de conclusão do dashboard (S03-07) e da apresentação (S03-08).

## 1. Resposta à pergunta principal

> **Migrar do Redis para o Valkey muda o desempenho de um cache?**

**Depende das *threads* de E/S.** Com 1 *thread* de E/S, não muda na prática: o Valkey 9.1.3 ficou de 0,7% a 1,4% mais lento que o Redis 8.10.3 na vazão, e o p99 dos dois ficou dentro de 5%, abaixo do limiar de relevância de 5% do plano. Com 4 *threads* de E/S, muda muito: o Valkey atendeu de 62% a 63% mais operações por segundo, com p99 de 38% a 39% menor, nas três cargas. Em qualquer configuração, o Valkey usou cerca de 13% menos memória (`used_memory`) para as mesmas 100.000 chaves. Tudo isso vale para o ambiente do grupo (uma máquina, Docker sobre WSL2, carga sintética), e não foi medido em produção.

## 2. O que o estudo mostrou

| Pergunta | Conclusão | Força, neste ambiente | Onde está |
|---|---|---|---|
| **Q1** — A vazão difere? | Com 1 *thread*: o Valkey é de 0,7% a 1,4% mais lento, uma diferença real (p Holm ≤ 0,0005) mas **pequena demais** para importar. Com 4 *threads*: o Valkey tem de **61,5% a 63,2% mais vazão** (IC entre 1,61 e 1,64), com as 40 execuções dele acima de todas as 40 do Redis | Alta para a direção e para "menos de 5%" com 1 *thread*; média para a magnitude com 4 *threads* | [resultados.md](resultados.md), seção 3 |
| **Q2** — A latência de cauda difere? | Com 1 *thread*: **equivalência prática** do p99 em `get` e `misto` (IC inteiro dentro de [0,95; 1,05]) e +1,7% no Valkey em `set`, pequeno demais. Com 4 *threads*: p99 do Valkey **38% a 39% menor** | Alta com 4 *threads*; média com 1, porque a diferença é da ordem da resolução de 0,008 ms do cliente | [resultados.md](resultados.md), seção 4 |
| **Q3** — A diferença depende das *threads*? | **Sim, e muito**, nas duas métricas e nas três cargas. De 1 para 4 *threads*, o Valkey multiplica a vazão por cerca de 2,7 e o Redis por cerca de 1,6 (R de 1,63 a 1,66); o p99 do Valkey cai 51% e o do Redis, 20% (R de 0,60 a 0,61). A coleta detectaria uma interação de 1% a 2% | Alta para a existência da interação; o estudo **não mostra a causa** | [resultados.md](resultados.md), seção 6 |
| **Q4** — A memória difere? | O Valkey usa de **12,5% a 12,9% menos** `used_memory` nas seis combinações, cerca de 2,1 MiB a menos para 100.000 chaves. A carga quase não muda a memória; com 4 *threads*, os dois usam cerca de 0,53 MiB a mais | Alta para `used_memory`; nada se afirma sobre o RSS | [resultados.md](resultados.md), seção 5 |

**Sensibilidade.** O piloto previa que só diferenças de 13% a 16% seriam detectadas com 40 repetições. A coleta teve muito menos ruído (CV mediano da vazão de 0,9%, contra 11,9% no piloto), e 5% passou a ser detectado com folga. Por isso nenhuma comparação ficou inconclusiva, e as diferenças de cerca de 1% com 1 *thread* apareceram como "pequenas demais", e não como "inconclusivas" ([resultados.md](resultados.md), seção 7).

**Concordância entre métodos.** O Welch concordou com o Mann-Whitney nas 24 comparações; a análise pareada por bloco, em 23 das 24, e a única discordância (p50 com 1 *thread*, carga `get`) fica abaixo de 5% nas duas leituras; a ANOVA com bloco concordou com a ART-ANOVA nas 6 linhas da Q3 ([resultados.md](resultados.md), seções 4, 6 e 8).

## 3. O que isso significa para quem usa

As duas perguntas da seção 1 do enunciado, para quem opera um cache:

**Se o servidor roda com 1 *thread* de E/S, migrar para o Valkey não traz ganho de desempenho.** As diferenças medidas ficam abaixo de 5% e, na vazão, a favor do Redis. Os motivos para migrar, nesse caso, são outros: o preço do serviço gerenciado (na AWS, o nó com Valkey custa 20% menos, o que não depende do experimento), a licença e a memória.

**Se é possível ligar as *threads* de E/S, a migração muda o desempenho de forma grande.** Com 4 *threads*, o Valkey atendeu cerca de 62% mais operações por segundo, com latência de cauda menor. No papel, isso equivale a **cerca de 38% a 39% menos nós** para a mesma carga. No cenário da S03-02 (6 milhões de operações por segundo, nós de 4 vCPU da AWS), seriam de 15 a 17 nós a menos e de 49% a 52% menos custo por mês, somando o desempenho e o preço menor ([impacto.md](impacto.md), seções 1 e 3).

**A memória ajuda, mas não vira dinheiro sozinha.** O Valkey usou cerca de 13% menos `used_memory` (cerca de 22 MB a menos por milhão de chaves de 100 bytes, talvez 18 MB descontando a parte fixa). Isso só reduz custo se a memória, e não a vazão, for o que limita o *cluster* ([impacto.md](impacto.md), seção 4).

**Recomendação prática.**

1. Antes de decidir, conferir com quantas *threads* de E/S o servidor roda hoje e com quantas pode rodar. É isso que decide se a migração muda o desempenho.
2. Com as *threads* ligadas, vale testar o Valkey **no próprio ambiente e com a própria carga**, porque a magnitude medida aqui (62%) pode não se repetir em outra máquina, na nuvem ou com outro tráfego.
3. Com 1 *thread*, a decisão não deve se apoiar em desempenho: pesam preço, licença e memória.
4. Num serviço gerenciado, conferir como o provedor configura as *threads* de E/S de cada motor. O estudo não verificou isso, e quase toda a diferença de desempenho depende dessa configuração ([impacto.md](impacto.md), seção 6).

## 4. Expectativa × resultado

A expectativa foi escrita antes da coleta ([cenario.md](cenario.md), seção 7). A comparação completa está no [resultados.md](resultados.md), seção 9. Em resumo:

| O grupo esperava | O estudo encontrou | Leitura |
|---|---|---|
| Empate técnico com 1 *thread* | Diferença real de cerca de 1% a favor do Redis na vazão, abaixo de 5% | Confirmada no sentido prático; a pequena vantagem do Redis não era prevista |
| Valkey de 5% a 20% mais rápido com 4 *threads*, menos em `misto` | De 62% a 63% mais rápido, igual nas três cargas | Direção confirmada; magnitude cerca de três vezes o topo da faixa; a diferença menor em `misto` não se confirmou |
| p99 igual ou menor no Valkey | Equivalente com 1 *thread*; 38% a 39% menor com 4 | Confirmada |
| Interação: o Valkey ganha mais com *threads* | Interação grande na vazão e no p99, nas três cargas | Confirmada, inclusive no p99, que a expectativa não citava |
| Valkey com 10% a 20% menos memória, sem efeito das *threads* | 12,5% a 12,9% a menos; as *threads* acrescentam cerca de 0,53 MiB aos dois | Confirmada na diferença entre servidores; não confirmada quanto às *threads* |

A maior surpresa foi o tamanho da vantagem com 4 *threads*. Ela combina com o anúncio do novo modelo de *threads* de E/S do Valkey 8, mas o estudo **não testou** essa explicação: ela continua sendo hipótese.

## 5. Força da evidência

O estudo é um **experimento controlado em laboratório**, fatorial 2 × 2 × 3 em 40 blocos com ordem aleatorizada, classificado pelo grupo no nível de evidência **intermediário**: há manipulação, comparação e randomização, mas é um único experimento, de um grupo, numa máquina, sem replicação independente ([categorias.md](categorias.md), seção 8).

O que fortalece a evidência: as perguntas, os testes, as famílias de Holm, o limiar de 5% e o método da Q3 foram fixados antes da coleta; a coleta teve 480 execuções sem falhas; os métodos concordaram; o piloto já mostrava o mesmo sentido.

A randomização sustenta uma conclusão de **causa dentro do ambiente do grupo**. Ela não diz nada sobre outro ambiente: sensibilidade não é validade externa.

## 6. Limitações

As ameaças completas estão no [ameacas-validade.md](ameacas-validade.md), e o que não se pode afirmar sobre o impacto, no [impacto.md](impacto.md), seção 6. As que mais pesam na conclusão:

| Limitação | Efeito na conclusão | Ameaça |
|---|---|---|
| Uma máquina (notebook), Docker sobre WSL2 | Os valores absolutos não se transferem, e nem a razão está garantida fora deste ambiente | E1 |
| Servidor isolado, sem persistência, réplica ou *cluster*, em rede virtual | Nada se afirma sobre um cache em produção | E3 |
| Uso de CPU do cliente de carga não verificado na coleta | A vantagem do Valkey com 4 *threads* pode ser **maior** que a medida, e não menor | K5 |
| Configuração padrão de cada imagem e CPUs fixadas | O resultado vale para as imagens oficiais com esta configuração, e não para servidores ajustados; o mapeamento das CPUs pode explicar parte da interação | I4 |
| Carga sintética (100 bytes, 48 conexões, *pipeline* 1) e só 1 ou 4 *threads* | Não representa o tráfego de uma aplicação, nem outros níveis de *threads* | K2, E4 |
| Duas versões fixas (Redis 8.10.3 e Valkey 9.1.3) | O resultado pode mudar com outras versões; o ElastiCache for Redis OSS, cujo preço foi usado, vai só até a 7.1 | E2 |
| p99 do histograma do cliente, em laço fechado, com degraus de 0,008 ms | Vale como comparação relativa, não como valor absoluto | C4, K1 |
| `used_memory` no lugar do RSS | A memória vista pelo sistema pode diferir | K3 |
| Impacto calculado, e não medido | Nós e dólares são um mínimo teórico para comparar os servidores, e não um dimensionamento nem o custo de migrar | K1, E3 |

**Ficaram sem mitigação no tempo do laboratório:** a CPU do cliente (K5), o RSS (K3), outras máquinas e produção (E1, E3) e outras cargas e níveis de *threads* (K2, E4). Medir qualquer uma delas exigiria repetir a coleta ([ameacas-validade.md](ameacas-validade.md), seção 7).

## 7. Para estudos futuros

O que os dados não sustentam com força fica como hipótese, e não como resultado:

1. **Por que o Valkey ganha mais com *threads* de E/S.** A explicação do novo modelo de *threads* é a mais provável, mas não foi testada. Um estudo poderia variar o número de *threads* (2, 4, 8) e medir a CPU do servidor por *thread*.
2. **A magnitude real com 4 *threads*.** Repetir a coleta medindo a CPU do cliente diria se os 62% são um limite inferior.
3. **Outro ambiente.** Repetir em Linux nativo, em outra máquina ou por outro grupo, e obter o mesmo padrão, aumentaria o nível de evidência.
4. **Serviço gerenciado.** Medir no ElastiCache, de fora e sem teste de carga, ou conferir a configuração de *threads* de cada motor, ligaria o resultado ao preço usado no impacto.
5. **Produção.** Comparar dados de operação de quem migrou daria evidência observacional, com maior validade externa e menor controle.

## 8. Histórico de versões

| Data | Versão | Mudança |
|---|---|---|
| 02/12/2026 | 1 | Primeira versão (S03-04), com os resultados da S02 e o impacto da S03-02 |
