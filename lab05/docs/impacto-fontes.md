# Lab05 — Números públicos de uso e de custo

Documento da Issue S03-01 (#306). São os números que a S03-02 (#307) usa para estimar o impacto, cada um com o que mede, a fonte e a data de acesso. O cálculo do impacto não é feito aqui.

Todas as fontes foram acessadas em **02/12/2026**. Todas são **primárias**: páginas do próprio provedor, projeto, distribuição ou pesquisa. Primária não quer dizer neutra, porque várias são de quem vende o serviço.

## 1. Cenário de preço

O preço muda com a região, o tipo de nó e a forma de contratação. O cenário fixado é:

| Item | Cenário principal | Segundo provedor |
|---|---|---|
| Serviço | Amazon ElastiCache, *cluster* de nós | Google Cloud Memorystore (Valkey e Redis Cluster) |
| Região | `us-east-1` (norte da Virgínia) | `us-central1` (Iowa) |
| Contratação | Sob demanda, sem reserva | Preço padrão (*Default*), sem compromisso |
| Nó | `cache.r7g.xlarge` (4 vCPU, 26,32 GiB, ARM Graviton3) | `highmem-medium` (2 vCPU, 13 GB) |

O nó principal tem 4 vCPU porque o servidor, na coleta, rodou preso a 4 CPUs lógicas (`cpuset` 0-3 no [compose.yaml](../compose.yaml)). A equivalência é só de contagem: uma vCPU desse nó ARM e uma CPU lógica do notebook x86 não são a mesma coisa. O Memorystore não oferece nó de 4 vCPU; os tamanhos vizinhos são `highmem-medium` (2) e `highmem-xlarge` (8). As vCPU do Google vêm da [especificação de nós do Memorystore for Valkey](https://docs.cloud.google.com/memorystore/docs/valkey/instance-node-specification); não conferimos uma tabela separada para o Redis Cluster.

## 2. Preço por nó-hora

| Número | Unidade | O que mede | Fonte | Data de acesso | Tipo |
|---:|---|---|---|---|---|
| 0,3496 | USD por nó-hora | ElastiCache for **Valkey**, `cache.r7g.xlarge`, `us-east-1` | [AWS, preços do ElastiCache](https://aws.amazon.com/elasticache/pricing/) | 02/12/2026 | primária |
| 0,437 | USD por nó-hora | ElastiCache for **Redis OSS**, `cache.r7g.xlarge`, `us-east-1` | [AWS, preços do ElastiCache](https://aws.amazon.com/elasticache/pricing/) | 02/12/2026 | primária |
| 0,1752 | USD por nó-hora | ElastiCache for **Valkey**, `cache.r7g.large` (2 vCPU, 13,07 GiB), `us-east-1` | [AWS, preços do ElastiCache](https://aws.amazon.com/elasticache/pricing/) | 02/12/2026 | primária |
| 0,219 | USD por nó-hora | ElastiCache for **Redis OSS**, `cache.r7g.large`, `us-east-1` | [AWS, preços do ElastiCache](https://aws.amazon.com/elasticache/pricing/) | 02/12/2026 | primária |
| 0,252 | USD por nó-hora | ElastiCache for **Valkey**, `cache.m7g.xlarge` (4 vCPU, 12,93 GiB), `us-east-1` | [AWS, preços do ElastiCache](https://aws.amazon.com/elasticache/pricing/) | 02/12/2026 | primária |
| 0,315 | USD por nó-hora | ElastiCache for **Redis OSS**, `cache.m7g.xlarge`, `us-east-1` | [AWS, preços do ElastiCache](https://aws.amazon.com/elasticache/pricing/) | 02/12/2026 | primária |
| 0,1264 | USD por nó-hora | ElastiCache for **Valkey**, `cache.m7g.large` (2 vCPU, 6,38 GiB), `us-east-1` | [AWS, preços do ElastiCache](https://aws.amazon.com/elasticache/pricing/) | 02/12/2026 | primária |
| 0,158 | USD por nó-hora | ElastiCache for **Redis OSS**, `cache.m7g.large`, `us-east-1` | [AWS, preços do ElastiCache](https://aws.amazon.com/elasticache/pricing/) | 02/12/2026 | primária |
| 0,1923 | USD por nó-hora | Memorystore for **Valkey**, `highmem-medium`, `us-central1` | [Google, preços do Memorystore for Valkey](https://cloud.google.com/memorystore/valkey/pricing) | 02/12/2026 | primária |
| 0,1923 | USD por nó-hora | Memorystore for **Redis Cluster**, `redis-highmem-medium`, `us-central1` | [Google, preços do Memorystore for Redis Cluster](https://cloud.google.com/memorystore/cluster/pricing) | 02/12/2026 | primária |
| 0,8581 | USD por nó-hora | Memorystore for **Valkey**, `highmem-xlarge` (8 vCPU, 58 GB), `us-central1` | [Google, preços do Memorystore for Valkey](https://cloud.google.com/memorystore/valkey/pricing) | 02/12/2026 | primária |
| 0,8581 | USD por nó-hora | Memorystore for **Redis Cluster**, `redis-highmem-xlarge`, `us-central1` | [Google, preços do Memorystore for Redis Cluster](https://cloud.google.com/memorystore/cluster/pricing) | 02/12/2026 | primária |
| 20 | % a menos | Desconto anunciado do Valkey nos nós do ElastiCache, em relação aos outros motores (anúncio de 08/10/2024) | [AWS, anúncio do ElastiCache for Valkey](https://aws.amazon.com/about-aws/whats-new/2024/10/amazon-elasticache-valkey/) | 02/12/2026 | primária |
| 33 | % a menos | Desconto anunciado do Valkey no ElastiCache Serverless (anúncio de 08/10/2024) | [AWS, anúncio do ElastiCache for Valkey](https://aws.amazon.com/about-aws/whats-new/2024/10/amazon-elasticache-valkey/) | 02/12/2026 | primária |

O que a tabela mostra:

- **Na AWS há diferença de preço.** Nos quatro tipos de nó listados, o Valkey custa 80% do Redis OSS, como no anúncio.
- **No Google não há.** Em `us-central1`, o preço padrão é igual nos sete tipos que aparecem nas duas tabelas (de `shared-core-nano` a `highmem-2xlarge`).
- **A Aiven também não diferencia:** a empresa diz oferecer o Valkey com os mesmos planos e preços do seu serviço compatível com Redis ([blog da Aiven](https://aiven.io/blog/seamlessly-migrating-15k-redis-servers-to-valkey)).
- **A cobrança difere:** o ElastiCache cobra cada hora parcial de nó como hora cheia; o Memorystore cobra por segundo.

## 3. Escala de uso

| Número | Unidade | O que mede | Fonte | Data de acesso | Tipo |
|---:|---|---|---|---|---|
| 2,3 quatrilhões | requisições por dia (pico) | Amazon ElastiCache, todos os motores juntos, no Prime Day (23 a 26/06/2026) | [AWS News Blog, 06/10/2026](https://aws.amazon.com/blogs/aws/all-the-numbers-amazon-prime-day-2026-powered-by-aws/) | 02/12/2026 | primária |
| 2,1 trilhões | requisições em um minuto (pico) | Idem | [AWS News Blog, 06/10/2026](https://aws.amazon.com/blogs/aws/all-the-numbers-amazon-prime-day-2026-powered-by-aws/) | 02/12/2026 | primária |
| centenas de milhares | clientes | Clientes do ElastiCache, todos os motores, em 08/10/2024 | [AWS, anúncio do ElastiCache for Valkey](https://aws.amazon.com/about-aws/whats-new/2024/10/amazon-elasticache-valkey/) | 02/12/2026 | primária |
| ≈ 15.000 | serviços | Serviços Redis que a Aiven administrava em agosto de 2024 e migrou para Valkey (publicado em 23/09/2025) | [blog da Aiven](https://aiven.io/blog/seamlessly-migrating-15k-redis-servers-to-valkey) | 02/12/2026 | primária |
| ≈ 4.000 | serviços | Parte dessa migração iniciada pelos próprios clientes | [blog da Aiven](https://aiven.io/blog/seamlessly-migrating-15k-redis-servers-to-valkey) | 02/12/2026 | primária |
| ≈ 11.000 | serviços | Parte feita automaticamente na manutenção, depois do anúncio de fim de vida do Redis na Aiven | [blog da Aiven](https://aiven.io/blog/seamlessly-migrating-15k-redis-servers-to-valkey) | 02/12/2026 | primária |
| 120.000 a 130.000 | ops/s por nó de 2 vCPU | Medição do Google com `memtier_benchmark` no Memorystore for Valkey, `us-central1`, dados de 1 KiB (a medição não tem data; a página foi atualizada em 10/11/2026) | [Google, especificação de nós](https://docs.cloud.google.com/memorystore/docs/valkey/instance-node-specification) | 02/12/2026 | primária |
| ≈ 6 milhões (*over 6M RPS*) | requisições por segundo | Um dos maiores casos de uso iniciais do CacheFront, o cache da Uber sobre **Redis**, com 99% de acertos. É a carga de referência do [impacto.md](impacto.md) | [blog de engenharia da Uber, 15/02/2024](https://www.uber.com/us/en/blog/how-uber-serves-over-40-million-reads-per-second-using-an-integrated-cache) | 02/12/2026 | primária |
| ≈ 3.000 | núcleos de CPU de Redis | O que a Uber diz usar nesse caso de uso (com cerca de 99,9% de acertos no texto) | [blog de engenharia da Uber, 15/02/2024](https://www.uber.com/us/en/blog/how-uber-serves-over-40-million-reads-per-second-using-an-integrated-cache) | 02/12/2026 | primária |
| mais de 150 milhões | linhas por segundo (pico) | CacheFront inteiro | [blog de engenharia da Uber, 26/08/2025](https://www.uber.com/us/en/blog/how-uber-serves-over-150-million-reads/) | 02/12/2026 | primária |

Os números do Prime Day e de clientes são do ElastiCache inteiro: **não podem ser atribuídos ao Redis nem ao Valkey**. Os da Uber são de um cache sobre Redis; não encontramos um equivalente público para o Valkey. As linhas da Uber foram acrescentadas na S03-02, para fixar a carga de referência.

## 4. Pendências da #276

### 4.1 Migrações com fonte primária

Além da Aiven (seção 3):

| Número | Unidade | O que mede | Fonte | Data de acesso | Tipo |
|---:|---|---|---|---|---|
| 14 | dias de transição | Arch Linux: o Valkey substitui o Redis no repositório `[extra]`; depois do prazo, o pacote `redis` vai para o AUR (notícia de 17/04/2025) | [Arch Linux, notícia](https://archlinux.org/news/valkey-to-replace-redis-in-the-extra-repository/) | 02/12/2026 | primária |
| 3.20.0 | versão da distribuição | Alpine Linux: o Valkey substituiu o Redis no repositório principal; o `redis` passou para o `community`, sem atualizar além da 7.2.x | [Alpine, notas da 3.20.0](https://wiki.alpinelinux.org/wiki/Release_Notes_for_Alpine_3.20.0) | 02/12/2026 | primária |
| 41 | versão da distribuição | Fedora: versão-alvo da troca do Redis pelo Valkey, aprovada pelo comitê de engenharia (FESCo) por 8 votos a 0 | [proposta de mudança](https://fedoraproject.org/wiki/Changes/Replace_Redis_With_Valkey) e [FESCo #3203](https://pagure.io/fesco/issue/3203) | 02/12/2026 | primária |

Nas três, o motivo da troca foi a mudança de licença do Redis. Uma distribuição trocar o pacote mostra uma decisão de empacotamento, não quantas instalações usam um ou outro em produção.

### 4.2 Oferta gerenciada do Redis

| Número | Unidade | O que mede | Fonte | Data de acesso | Tipo |
|---:|---|---|---|---|---|
| 7.1 | versão do Redis OSS | Versão mais nova do Redis OSS aceita pelo Amazon ElastiCache | [AWS, versões suportadas](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/engine-versions.html) | 02/12/2026 | primária |
| 7.x | versão do Redis | Versão do Redis *open source* em que se baseia o Memorystore for Redis Cluster | [Google, visão geral do Redis Cluster](https://docs.cloud.google.com/memorystore/docs/cluster/memorystore-for-redis-cluster-overview) | 02/12/2026 | primária |

Páginas de produto: [Amazon ElastiCache (Redis OSS e Valkey)](https://aws.amazon.com/elasticache/redis/), [Google Cloud Memorystore](https://cloud.google.com/memorystore) e [Azure Managed Redis](https://azure.microsoft.com/en-us/products/managed-redis).

### 4.3 Base do Stack Overflow Developer Survey

O 2,4% do Valkey em 2025 é de **todos os respondentes** da pergunta sobre bancos de dados, não só dos profissionais.

| Número | Unidade | O que mede | Fonte | Data de acesso | Tipo |
|---:|---|---|---|---|---|
| 2,4 | % | Valkey, 2025, todos os respondentes (26.083 respostas) | [Pesquisa 2025](https://survey.stackoverflow.co/2025/technology) | 02/12/2026 | primária |
| 28 | % | Redis, 2025, todos os respondentes (26.083 respostas) | [Pesquisa 2025](https://survey.stackoverflow.co/2025/technology) | 02/12/2026 | primária |
| 2,5 | % | Valkey, 2025, desenvolvedores profissionais (21.126 respostas) | [Pesquisa 2025](https://survey.stackoverflow.co/2025/technology) | 02/12/2026 | primária |
| 30,7 | % | Redis, 2025, desenvolvedores profissionais (21.126 respostas) | [Pesquisa 2025](https://survey.stackoverflow.co/2025/technology) | 02/12/2026 | primária |
| 5,0 | % | Valkey, 2026, todos os respondentes (603 de 12.061) | [Pesquisa 2026, dados completos](https://survey.stackoverflow.co/2026/technology/data) | 02/12/2026 | primária |
| 28,3 | % | Redis, 2026, todos os respondentes (3.414 de 12.061) | [Pesquisa 2026, dados completos](https://survey.stackoverflow.co/2026/technology/data) | 02/12/2026 | primária |

Isto **corrige o `software.md`**, que dizia que o Valkey não aparecia em 2026 e tratava 3.414 como o total de respostas. A página de resumo de 2026 mostra só os dez primeiros bancos; o Valkey está nos dados completos. As duas edições têm amostras de tamanhos bem diferentes, então a passagem de 2,4% para 5,0% não deve ser lida como uma medida precisa de crescimento.

## 5. O que os fornecedores anunciam de desempenho

Item opcional da Issue, para a S03-02 confrontar com o que medimos. São valores "até", medidos pelo próprio fornecedor, em outro equipamento e com outra carga. A nossa carga usa valores de 100 bytes, *pipeline* 1, 48 conexões e 1 ou 4 *threads* de E/S.

| Número | Unidade | O que mede | Fonte | Data de acesso | Tipo |
|---:|---|---|---|---|---|
| até 112 | % a mais de vazão | Redis 8 com `io-threads` 8 em CPU Intel de vários núcleos; o ganho depende dos comandos | [Redis 8 GA, 01/05/2025](https://redis.io/blog/redis-8-ga/) | 02/12/2026 | primária |
| 2,1 milhões | requisições por segundo | Valkey 9.1.0 em um servidor, valores de 512 bytes, 9 *threads* de E/S e *pipeline* 10 | [Valkey 9.1, 19/05/2026](https://valkey.io/blog/valkey-9-1-delivers-improvements-in-security-performance-and-more/) | 02/12/2026 | primária |
| até 17 | % a mais de vazão | Valkey 9.1.0, novo modelo de *threads* de E/S, em vários tipos de carga | [Valkey 9.1, 19/05/2026](https://valkey.io/blog/valkey-9-1-delivers-improvements-in-security-performance-and-more/) | 02/12/2026 | primária |
| até 20 | % a menos de memória | Valkey 9.1.0, *strings* com menos de 128 bytes | [Valkey 9.1, 19/05/2026](https://valkey.io/blog/valkey-9-1-delivers-improvements-in-security-performance-and-more/) | 02/12/2026 | primária |

## 6. Cuidados para a S03-02

- **O "Redis" gerenciado não é o que medimos.** Comparamos Redis 8.10.3 com Valkey 9.1.3, mas o ElastiCache vai até o Redis OSS 7.1 e o Memorystore for Redis Cluster usa o 7.x. Os preços acima são desses serviços.
- **O equipamento é outro.** Os nós `r7g` e `m7g` são ARM; a coleta rodou em um notebook x86 com Docker sobre WSL2. A razão de vazão que medimos não se transfere sozinha para esses nós (ver as [ameaças à validade](ameacas-validade.md)).
- **Preço e desempenho são efeitos separados.** O desconto da AWS vale por nó-hora, com qualquer vazão. Precisar de menos nós seria um segundo efeito, que depende de a nossa razão valer na nuvem. Convém mostrar os dois separados.
- **No Google, só o desempenho mudaria o custo,** porque o preço do nó é o mesmo.
- **Preços mudam.** Valem para a data de acesso; se o documento final for fechado depois, repetir a consulta.
