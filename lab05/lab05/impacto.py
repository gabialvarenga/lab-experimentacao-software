"""Impacto: quantos nós de cache e quanto por mês uma carga de referência pede com cada servidor (S03-02).

`calcular(comparacoes, precos, cenario)` lê as razões de medianas Valkey ÷ Redis e os seus IC
(`comparacoes.csv`, S02-06), os preços por nó-hora (`dados/impacto/precos.csv`, S03-01) e o cenário
(`CENARIO`) e devolve uma linha por combinação e caso: `pior`, `central` e `melhor` para o Valkey,
isto é, o IC inteiro e não só o valor central. `python -m lab05 impacto` grava o resultado em
`<pasta da coleta>/analise/impacto.csv`. Os números e o que não se pode afirmar estão em
`docs/impacto.md`.

**Hipótese do cálculo.** A capacidade de um nó com Redis é a mediana de vazão do Redis medida na
coleta, e a de um nó com Valkey é essa mediana vezes a razão. Os nós são arredondados para cima. Não
há folga, réplica nem limite de memória: é o mínimo teórico com cada nó no ritmo do *benchmark*, e não
um dimensionamento.

**Dois efeitos na economia** (positiva quando o Valkey sai mais barato), que somam o total:

| Coluna | Conta |
|---|---|
| `economia_desempenho_usd_mes` | (nós do Redis − nós do Valkey) × preço do Redis |
| `economia_preco_usd_mes` | nós do Valkey × (preço do Redis − preço do Valkey) |

O cenário fica aqui, e não no `config.yaml`, porque o arquivo está congelado para a coleta (tag
`lab05-coleta-congelada`).
"""

import math
from pathlib import Path

import pandas as pd

from lab05 import testes

PRECOS = Path("dados") / "impacto" / "precos.csv"   # relativo à pasta do config
CENARIO = {
    # Carga de referência: um dos maiores casos de uso iniciais do cache da Uber sobre Redis ("over 6M RPS").
    "carga_ops_s": 6_000_000,
    "fonte_carga": "https://www.uber.com/us/en/blog/how-uber-serves-over-40-million-reads-per-second-using-an-integrated-cache",
    "data_acesso_carga": "02/12/2026",
    # Nó principal da S03-01: 4 vCPU, como as 4 CPUs lógicas do servidor na coleta.
    "provedor": "aws",
    "regiao": "us-east-1",
    "no": "cache.r7g.xlarge",
    "horas_mes": 730,        # 365 × 24 ÷ 12
    "chaves": 100_000,       # chaves da pré-carga, às quais a memória medida se refere
}
CASOS = ("pior", "central", "melhor")   # do ponto de vista do Valkey
RELEVANTE, _, _, INCONCLUSIVO = testes.SITUACOES
COLUNAS = [
    "metrica", "io_threads", "carga", "caso", "situacao", "razao",
    "capacidade_no_redis_ops_s", "capacidade_no_valkey_ops_s", "nos_redis", "nos_valkey", "nos_a_menos",
    "capacidade_poupada_fracao", "custo_redis_usd_mes", "custo_valkey_usd_mes",
    "economia_desempenho_usd_mes", "economia_preco_usd_mes", "economia_total_usd_mes", "economia_total_fracao",
    "limite_diferenca", "limite_desempenho_usd_mes",
    "memoria_poupada_fracao", "gb_a_menos_por_milhao_chaves",
]
INTEIRAS = ("nos_redis", "nos_valkey", "nos_a_menos")


def carregar_precos(caminho) -> pd.DataFrame:
    """A tabela de preços; levanta `FileNotFoundError` se não existe."""
    caminho = Path(caminho)
    if not caminho.exists():
        raise FileNotFoundError(f"{caminho} não existe: é a tabela de preços da S03-01 (docs/impacto-fontes.md)")
    return pd.read_csv(caminho)


def precos_do_no(precos: pd.DataFrame, cenario: dict) -> dict:
    """USD por nó-hora de cada servidor no nó do cenário. Exige uma linha por servidor, com fonte e data."""
    no = precos[(precos["provedor"] == cenario["provedor"]) & (precos["regiao"] == cenario["regiao"])
                & (precos["no"] == cenario["no"])]
    saida = {}
    for servidor in ("redis", "valkey"):
        linha = no[no["servidor"] == servidor]
        if len(linha) != 1:
            raise ValueError(f"preço de {servidor} em {cenario['provedor']}/{cenario['regiao']}/{cenario['no']}: "
                             f"esperada 1 linha, há {len(linha)}")
        linha = linha.iloc[0]
        if pd.isna(linha["fonte"]) or pd.isna(linha["data_acesso"]):
            raise ValueError(f"preço de {servidor} sem fonte ou sem data de acesso")
        if not linha["usd_por_no_hora"] > 0:
            raise ValueError(f"preço de {servidor} tem de ser positivo")
        saida[servidor] = float(linha["usd_por_no_hora"])
    return saida


def nos(carga_ops_s: float, capacidade_ops_s: float) -> int:
    """Nós inteiros para a carga. A folga de 1e-9 evita um nó a mais por erro de ponto flutuante."""
    return math.ceil(carga_ops_s / capacidade_ops_s - 1e-9)


def _razoes(linha) -> dict:
    """Razão de cada caso. Na vazão, mais é melhor para o Valkey; na memória, menos."""
    baixo, alto = linha.ic_inf, linha.ic_sup
    pior, melhor = (baixo, alto) if linha.metrica == "ops_s" else (alto, baixo)
    razoes = {"pior": pior, "central": linha.razao_medianas, "melhor": melhor}
    if not all(r > 0 for r in razoes.values()):
        raise ValueError(f"razão tem de ser positiva ({linha.metrica}, {linha.io_threads} threads, {linha.carga})")
    return razoes


def _vazao(linha, precos: dict, cenario: dict) -> list:
    carga, horas = cenario["carga_ops_s"], cenario["horas_mes"]
    capacidade = linha.mediana_redis
    n_redis = nos(carga, capacidade)
    razoes = _razoes(linha)
    custo_redis = n_redis * precos["redis"] * horas
    limite, limite_usd = None, None
    if linha.situacao == INCONCLUSIVO:   # sem conclusão sobre a direção: o impacto vira um limite
        limite = max(abs(linha.ic_inf - 1), abs(linha.ic_sup - 1))
        limite_usd = max(abs(n_redis - nos(carga, capacidade * r)) for r in (linha.ic_inf, linha.ic_sup)) * precos["redis"] * horas
    saida = []
    for caso in CASOS:
        razao = razoes[caso]
        n_valkey = nos(carga, capacidade * razao)
        custo_valkey = n_valkey * precos["valkey"] * horas
        saida.append({
            "caso": caso, "razao": razao,
            "capacidade_no_redis_ops_s": capacidade, "capacidade_no_valkey_ops_s": capacidade * razao,
            "nos_redis": n_redis, "nos_valkey": n_valkey, "nos_a_menos": n_redis - n_valkey,
            "capacidade_poupada_fracao": 1 - 1 / razao,   # sem o arredondamento dos nós
            "custo_redis_usd_mes": custo_redis, "custo_valkey_usd_mes": custo_valkey,
            "economia_desempenho_usd_mes": (n_redis - n_valkey) * precos["redis"] * horas,
            "economia_preco_usd_mes": n_valkey * (precos["redis"] - precos["valkey"]) * horas,
            "economia_total_usd_mes": custo_redis - custo_valkey,
            "economia_total_fracao": (custo_redis - custo_valkey) / custo_redis,
            "limite_diferenca": limite, "limite_desempenho_usd_mes": limite_usd,
        })
    return saida


def _memoria(linha, cenario: dict) -> list:
    """GB (10⁹ bytes) que o Valkey usa a menos por milhão de chaves, levando a diferença inteira às chaves."""
    saida = []
    for caso, razao in _razoes(linha).items():
        a_menos = linha.mediana_redis * (1 - razao)
        saida.append({"caso": caso, "razao": razao, "memoria_poupada_fracao": 1 - razao,
                      "gb_a_menos_por_milhao_chaves": a_menos / cenario["chaves"] * 1_000_000 / 1e9})
    return saida


def calcular(comparacoes: pd.DataFrame, precos: pd.DataFrame, cenario: dict) -> pd.DataFrame:
    """Impacto de cada comparação de vazão (nós e custo) e de memória (GB), nos três casos.

    A memória (Q4) só entra quando a diferença é relevante. A latência não vira nós nem custo.
    """
    if not cenario["carga_ops_s"] > 0:
        raise ValueError("a carga de referência tem de ser positiva")
    preco = precos_do_no(precos, cenario)
    linhas = []
    for linha in comparacoes.itertuples(index=False):
        if linha.metrica == "ops_s":
            casos = _vazao(linha, preco, cenario)
        elif linha.metrica == "memoria_bytes" and linha.situacao == RELEVANTE:
            casos = _memoria(linha, cenario)
        else:
            continue
        base = {"metrica": linha.metrica, "io_threads": linha.io_threads, "carga": linha.carga, "situacao": linha.situacao}
        linhas.extend({**base, **caso} for caso in casos)
    tabela = pd.DataFrame(linhas, columns=COLUNAS)
    return tabela.astype({coluna: "Int64" for coluna in INTEIRAS})


def frase_limite(linha) -> str:
    """A leitura de uma comparação inconclusiva: o impacto como limite."""
    pct = f"{100 * linha['limite_diferenca']:.1f}".replace(".", ",")
    usd = f"{linha['limite_desempenho_usd_mes']:,.0f}".replace(",", ".")
    return (f"se existir diferença, ela é menor que {pct}%, o que equivale a no máximo US$ {usd} por mês "
            "pelo desempenho")


def gravar(tabela: pd.DataFrame, pasta) -> Path:
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / "impacto.csv"
    tabela.to_csv(caminho, index=False, lineterminator="\n")
    return caminho
