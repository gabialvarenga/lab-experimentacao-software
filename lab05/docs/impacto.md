# Lab05 — Impacto: nós de cache e custo

Documento da Issue S03-02 (#307). Traduz os resultados da coleta em **quantos nós de cache** uma mesma carga pediria com cada servidor, e **quanto isso custaria por mês** no preço público. Os preços e a carga vêm do [impacto-fontes.md](impacto-fontes.md); as razões, do [resultados.md](resultados.md). A seção 6, sobre o que não se pode afirmar, faz parte do resultado: **leia antes de citar qualquer número daqui**.

## 1. Em uma frase

Numa carga de 6 milhões de operações por segundo, no mínimo teórico e com os preços da AWS, **com 4 *threads* de E/S o Valkey pediria 15 a 17 nós a menos que o Redis e custaria de 49% a 52% menos por mês; com 1 *thread* ele pediria o mesmo número de nós ou um a mais, e a economia de 19% a 20% viria só do preço menor**.

## 2. Cenário

| Item | Valor | De onde vem |
|---|---|---|
| Carga de referência | 6.000.000 ops/s | Um caso de uso do cache da Uber sobre Redis (*over 6M RPS*, 15/02/2024), usado só como tamanho de carga |
| Nó | ElastiCache `cache.r7g.xlarge` (4 vCPU), `us-east-1`, sob demanda | Cenário principal da S03-01: 4 vCPU, como as 4 CPUs lógicas do servidor na coleta |
| Preço por nó-hora | Redis OSS US$ 0,437; Valkey US$ 0,3496 | [`dados/impacto/precos.csv`](../dados/impacto/precos.csv), com fonte e data por linha |
| Horas no mês | 730 | 365 × 24 ÷ 12 |
| Capacidade de um nó com Redis | Mediana de `ops_s` do Redis na coleta, por carga e `io_threads` (de 88 mil a 146 mil) | [`comparacoes.csv`](../dados/brutos/analise/comparacoes.csv) |
| Capacidade de um nó com Valkey | A do Redis × razão Valkey ÷ Redis | Idem, com o IC de 95% |

**Hipóteses do cálculo.** Um nó rende o que o contêiner rendeu na coleta; os nós somam sem perda; não há folga, réplica nem limite de memória; os nós são arredondados para cima. **O resultado é um mínimo teórico para comparar os dois servidores, e não um dimensionamento.**

**Casos.** *Pior*, *central* e *melhor* são do ponto de vista do Valkey: o limite do IC desfavorável, a razão de medianas e o limite favorável.

## 3. Vazão: nós e custo por mês

Quando os três casos dão o mesmo número, ele aparece uma vez. Nas outras células, a ordem é **pior / central / melhor**.

| `io_threads` | Carga | Valkey ÷ Redis [IC 95%] | Nós Redis | Nós Valkey | Custo Redis (US$/mês) | Custo Valkey (US$/mês) | Economia (US$/mês) | Economia (%) |
|---|---|---|---|---|---|---|---|---|
| 1 | set | 0,986 [0,982; 0,991] | 69 | 70 / 70 / 69 | 22.012 | 17.865 / 17.865 / 17.609 | 4.147 / 4.147 / 4.402 | 18,8 / 18,8 / 20,0 |
| 1 | get | 0,991 [0,987; 0,995] | 68 | 69 / 68 / 68 | 21.693 | 17.609 / 17.354 / 17.354 | 4.083 / 4.339 / 4.339 | 18,8 / 20,0 / 20,0 |
| 1 | misto | 0,993 [0,989; 0,996] | 68 | 69 | 21.693 | 17.609 | 4.083 | 18,8 |
| 4 | set | 1,632 [1,627; 1,638] | 43 | 26 | 13.717 | 6.635 | 7.082 | 51,6 |
| 4 | get | 1,615 [1,608; 1,620] | 41 | 26 | 13.079 | 6.635 | 6.444 | 49,3 |
| 4 | misto | 1,628 [1,623; 1,635] | 42 | 26 | 13.398 | 6.635 | 6.763 | 50,5 |

### 3.1 Quanto vem do desempenho e quanto vem do preço

Na AWS o Valkey tem duas vantagens que não se confundem: o nó custa 20% menos, com qualquer vazão, e a vazão pode pedir menos nós.

| `io_threads` | Carga | Pelo desempenho (US$/mês) | Pelo preço (US$/mês) | Total (US$/mês) |
|---|---|---|---|---|
| 1 | set | −319 / −319 / 0 | 4.466 / 4.466 / 4.402 | 4.147 / 4.147 / 4.402 |
| 1 | get | −319 / 0 / 0 | 4.402 / 4.339 / 4.339 | 4.083 / 4.339 / 4.339 |
| 1 | misto | −319 | 4.402 | 4.083 |
| 4 | set | 5.423 | 1.659 | 7.082 |
| 4 | get | 4.785 | 1.659 | 6.444 |
| 4 | misto | 5.104 | 1.659 | 6.763 |

"Pelo desempenho" é a diferença de nós ao preço do Redis; "pelo preço" é a diferença de preço nos nós do Valkey.

- **Com 1 *thread*, o desempenho joga contra o Valkey.** Ele é de 0,7% a 1,4% mais lento, o que custa **zero ou um nó a mais** (US$ 319 por mês). A diferença é "pequena demais" pela regra do plano; o sinal negativo é reportado como saiu.
- **Com 4 *threads*, o desempenho é a maior parte da economia:** cerca de três quartos do total.
- **Onde o preço é igual, sobra só o desempenho.** No Google Cloud (Memorystore, `us-central1`), o nó custa o mesmo para os dois. Sem o arredondamento, a mesma carga pediria de **38% a 39% menos nós** com o Valkey com 4 *threads*, e de 0,5% a 1,8% **mais** com 1 *thread*. O Memorystore não tem nó de 4 vCPU, então não calculamos o custo lá.

### 3.2 O que a Q3 acrescenta

A razão das razões da Q3 (1,63 a 1,66 na vazão) é a razão Valkey ÷ Redis com 4 *threads* dividida pela razão com 1. Em nós, na carga `get`:

| Servidor | Nós com 1 *thread* | Nós com 4 *threads* | Nós a menos |
|---|---|---|---|
| Redis | 68 | 41 | 27 (40%) |
| Valkey | 68 | 26 | 42 (62%) |

A vantagem de desempenho do Valkey **só existe com as *threads* de E/S ligadas**. Quem roda com 1 *thread* não tem por que esperar menos nós.

### 3.3 Comparações inconclusivas

Nenhuma comparação de vazão da coleta ficou inconclusiva. Se ficasse, o cálculo a apresentaria como limite ("se existir diferença, ela é menor que X%, o que equivale a no máximo US$ Y por mês pelo desempenho"), nas colunas `limite_diferenca` e `limite_desempenho_usd_mes`.

## 4. Memória (Q4)

A diferença é relevante nas seis combinações.

| `io_threads` | Memória a menos com o Valkey | GB a menos por milhão de chaves (pior / central / melhor) |
|---|---|---|
| 1 | 12,9% | 0,0224 / 0,0224 / 0,0225 |
| 4 | 12,5% | 0,0225 / 0,0225 / 0,0225 |

Isso é cerca de **22 MB a menos a cada milhão de chaves** com valores de 100 bytes (GB = 10⁹ bytes).

- **Pode estar superestimado.** A conta leva a diferença inteira para as chaves, mas parte dela é do servidor vazio. A coleta não gravou o `used_memory` vazio. Nas amostras de `INFO memory` usadas nos testes ([Redis](../tests/dados/info-memory-redis.txt) e [Valkey](../tests/dados/info-memory-valkey.txt), uma leitura de cada), o vazio é cerca de 0,45 MB menor no Valkey. Descontado esse valor, a diferença cairia para cerca de **18 MB por milhão de chaves**.
- **Não viramos isso em dinheiro.** O ganho de memória só reduziria nós se a memória, e não a vazão, limitasse o *cluster*, e o estudo não mede o RSS.

## 5. Como ler e como reproduzir

A partir de `lab05/`, depois do `analisar`:

```bash
python -m lab05 impacto
```

O comando grava [`impacto.csv`](../dados/brutos/analise/impacto.csv): 36 linhas, uma por combinação e caso (18 de vazão e 18 de memória).

| Coluna | Significado |
|---|---|
| `metrica`, `io_threads`, `carga`, `caso`, `situacao` | Combinação, caso (`pior`, `central`, `melhor`) e situação da comparação |
| `razao` | Valkey ÷ Redis do caso |
| `capacidade_no_redis_ops_s`, `capacidade_no_valkey_ops_s` | ops/s por nó |
| `nos_redis`, `nos_valkey`, `nos_a_menos` | Nós inteiros; `nos_a_menos` negativo quer dizer que o Valkey pede mais |
| `capacidade_poupada_fracao` | 1 − 1/razão: fração de nós poupada sem o arredondamento |
| `custo_redis_usd_mes`, `custo_valkey_usd_mes` | Custo mensal dos nós |
| `economia_desempenho_usd_mes`, `economia_preco_usd_mes`, `economia_total_usd_mes`, `economia_total_fracao` | Economia do Valkey; negativa quando ele sai mais caro |
| `limite_diferenca`, `limite_desempenho_usd_mes` | Só nas comparações inconclusivas |
| `memoria_poupada_fracao`, `gb_a_menos_por_milhao_chaves` | Só nas linhas de memória |

O código está em [`lab05/impacto.py`](../lab05/impacto.py), com o cenário em `CENARIO`. Para outra carga, mude `carga_ops_s`: o custo cresce quase em proporção, fora o arredondamento dos nós.

## 6. O que não se pode afirmar

| Não se pode afirmar que... | Por quê | Ameaça |
|---|---|---|
| ...uma empresa economizaria esses dólares | O cálculo é um mínimo teórico. A própria Uber diz usar cerca de **3.000 núcleos de Redis** no caso de 6 milhões de requisições por segundo; o nosso cálculo daria, com Redis, de 41 a 69 nós de 4 vCPU (164 a 276 vCPU). O texto não detalha quanto disso é folga, réplica, memória ou outra região, mas um parque real claramente não é dimensionado só pela vazão de *benchmark* | K1, E3 |
| ...a Uber economizaria ao trocar de servidor | A carga dela entra só como tamanho. Não conhecemos os valores, a taxa de escrita, a topologia nem o preço que ela paga | K2, E3 |
| ...a razão de vazão vale num servidor de produção | A coleta foi feita num notebook x86, com Docker sobre WSL2; os nós do cenário são ARM, em Linux | E1 |
| ...vale na nuvem com a configuração do provedor | Não conferimos como o ElastiCache configura as *threads* de E/S em cada motor. Não sabemos se lá vale a linha de 1 *thread*, a de 4 ou nenhuma, e quase toda a diferença de desempenho depende disso | I4, E4 |
| ...vale para o "Redis" que se contrata | Medimos o Redis 8.10.3; o ElastiCache for Redis OSS vai até a 7.1, e o preço comparado é o desse serviço | E2 |
| ...vale para outras versões | Os resultados são de Redis 8.10.3 e Valkey 9.1.3 | E2 |
| ...vale com rede real, réplicas, persistência ou *cluster* | Um servidor isolado, sem disco, na rede virtual do Docker. A soma linear de nós não foi medida | E3 |
| ...vale para o tráfego de uma aplicação | Carga sintética: valores de 100 bytes, 100.000 chaves, *pipeline* 1, 48 conexões, três cargas e só 1 ou 4 *threads* | K2, E4 |
| ...o p99 menor vira economia | A latência foi medida em laço fechado e não virou nós nem dinheiro. Também não se sabe a vazão que cada servidor sustenta com um limite de latência | K1 |
| ...a economia com 4 *threads* é exatamente essa | O uso de CPU do cliente de carga não foi verificado. Se ele limitou o Valkey, a razão real é **maior** que a medida | K5 |
| ...a memória poupada reduz a conta | Medimos `used_memory`, e não o RSS; parte da diferença pode ser fixa (seção 4) | K3 |
| ...este é o custo de migrar | Não entram migração, operação, transferência de dados, *backups*, reservas nem descontos | — |

As ameaças são as do [ameacas-validade.md](ameacas-validade.md).

**O que se pode afirmar:** nas condições deste estudo, com 4 *threads* de E/S, o Valkey 9.1.3 atendeu cerca de 62% a 63% mais operações por segundo que o Redis 8.10.3, o que **no papel** equivale a cerca de 38% a 39% menos nós para a mesma carga; com 1 *thread*, essa vantagem não existe. Na tabela de preços da AWS consultada em 02/12/2026, o nó com Valkey custa 20% menos, e isso não depende do experimento.
