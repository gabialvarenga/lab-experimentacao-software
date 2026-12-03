"""Dashboard interativo do Lab05 (Streamlit), numa página única (S02-09).

Rode a partir da pasta `lab05/`:

    python -m lab05 app            # ou: python -m streamlit run lab05/app.py

Dez seções. Método e resultados (S02-09): (1) o software e a pergunta, (2) como medimos, (3) dados e
deriva (G1 e G2), (4) resultados das Q1, Q2 e Q4 (G3 e tabela) e (5) a Q3 (G4 e tabela). Impacto e
conclusões (S03-07): (6) nós e custo para quem usa, (7) o que não se pode afirmar, (8) conclusões e
recomendação, (9) as 7 categorias e (10) o que veio dos labs anteriores. As seções 6 a 10 resumem os
documentos `impacto.md`, `conclusoes.md`, `categorias.md` e `reaproveitamento.md`, com link para cada um.

O app **só lê CSVs** já gravados pelo `executar` e pelo `analisar`: abrir a página nunca roda o
*benchmark*. Se um CSV falta, a seção que depende dele mostra um aviso com o comando que o gera, e as
outras seguem funcionando. As figuras são as de `lab05/graficos.py` (as mesmas do `python -m lab05
graficos`), e os textos que citam números os leem das tabelas, então não ficam defasados se a análise
for refeita.

As funções que não dependem do Streamlit (carregar os CSVs, montar as tabelas e as frases) ficam no
topo e são testadas sem interface; a página só é montada em `main`, chamada quando o Streamlit roda o
arquivo.
"""

import sys
from html import escape
from pathlib import Path

# `streamlit run lab05/app.py` põe a pasta do script no caminho, e não a pasta `lab05/` (o pacote):
# sem isto, `from lab05 import ...` falharia fora do `python -m`.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from lab05 import analise, config, executor, graficos, impacto  # noqa: E402

TITULO = "Lab05: Redis × Valkey"
INTEGRANTES = ("Brenda Evers", "Carlos José Gomes Batista Figueiredo", "Gabriela Alvarenga Cardoso")
LINK_DASHBOARD = "https://lab05-experimento.streamlit.app/"   # publicado no Streamlit Community Cloud (S03-06)
LINK_KANBAN = "https://github.com/users/gabialvarenga/projects/9"
LINK_REPOSITORIO = "https://github.com/gabialvarenga/lab-experimentacao-software/tree/main/lab05"
LINK_CENARIO = LINK_REPOSITORIO + "/docs/cenario.md"
LINK_PROTOCOLO = LINK_REPOSITORIO + "/docs/protocolo-execucao.md"
LINK_PLANO = LINK_REPOSITORIO + "/docs/plano-analise.md"
LINK_RESULTADOS = LINK_REPOSITORIO + "/docs/resultados.md"
LINK_AMEACAS = LINK_REPOSITORIO + "/docs/ameacas-validade.md"
LINK_IMPACTO = LINK_REPOSITORIO + "/docs/impacto.md"
LINK_CONCLUSOES = LINK_REPOSITORIO + "/docs/conclusoes.md"
LINK_CATEGORIAS = LINK_REPOSITORIO + "/docs/categorias.md"
LINK_REAPROVEITAMENTO = LINK_REPOSITORIO + "/docs/reaproveitamento.md"
LINK_SOFTWARE = LINK_REPOSITORIO + "/docs/software.md"

# Seção 1: os três critérios do enunciado (seção 2a), de docs/software.md, seções 3 e 4 (acesso em 17/11/2026)
CRITERIOS = (
    ("Real", "Servidor chave-valor em memória, com site, documentação e imagem oficiais, desde 2009",
     "Servidor chave-valor em memória da Linux Foundation, com site, documentação e imagem próprios, desde 2024"),
    ("Em operação", "Versão estável 8.10.3, de 26/10/2026, com várias linhas mantidas",
     "Versão estável 9.1.3, de 26/10/2026, com várias linhas mantidas"),
    ("Alto impacto", "11,70 bilhões de pulls no Docker Hub; 1º no DB-Engines (key-value); usado por 28,3% no Stack Overflow 2026",
     "410,6 milhões de pulls; Amazon ElastiCache for Valkey; a Aiven migrou cerca de 15 mil serviços; padrão no Alpine e no Arch"),
)

SECOES = (
    ("software", "1. O software e a pergunta"),
    ("medicao", "2. Como medimos"),
    ("dados", "3. Dados e deriva"),
    ("q1-q2-q4", "4. Resultados das Q1, Q2 e Q4"),
    ("q3", "5. A diferença depende das threads? (Q3)"),
    ("impacto", "6. O que isso significa para quem usa"),
    ("limites", "7. O que não se pode afirmar"),
    ("conclusoes", "8. Conclusões e recomendação"),
    ("categorias", "9. Como o estudo se classifica (7 categorias)"),
    ("reaproveitamento", "10. O que veio dos labs anteriores"),
)
TITULOS = dict(SECOES)

# Tabelas lidas de `<pasta da coleta>/analise/`; ausente = None
TABELAS = {
    "comparacoes": "comparacoes.csv",
    "q3": "q3.csv",
    "q3_detectavel": "q3-diferenca-detectavel.csv",
    "impacto": "impacto.csv",
}
COMANDO_COLETA = "python -m lab05 executar"
COMANDO_ANALISE = "python -m lab05 analisar"
COMANDO_IMPACTO = "python -m lab05 impacto"

# Seções 7, 9 e 10: resumos dos documentos (a fonte completa está no link de cada seção).
# (não se pode afirmar que..., por quê, ameaça) — de docs/impacto.md, seção 6
LIMITES = (
    ("uma empresa economizaria esses dólares", "o cálculo é um mínimo teórico: um parque real tem folga, réplicas e limite de "
     "memória, e não é dimensionado só pela vazão de um benchmark", "K1, E3"),
    ("a razão de vazão vale num servidor de produção", "a coleta foi num notebook x86 com Docker sobre WSL2; os nós do "
     "cenário são ARM, em Linux", "E1"),
    ("vale num serviço gerenciado", "não conferimos como o provedor configura as threads de E/S de cada motor, e quase toda a "
     "diferença de desempenho depende disso", "I4, E4"),
    ("vale para outras versões ou para o Redis que se contrata", "medimos o Redis 8.10.3 e o Valkey 9.1.3; o ElastiCache for "
     "Redis OSS, cujo preço foi usado, vai até a 7.1", "E2"),
    ("vale com rede real, réplicas, persistência ou cluster", "um servidor isolado, sem disco, na rede virtual do Docker", "E3"),
    ("vale para o tráfego de uma aplicação", "carga sintética: valores de 100 bytes, 100.000 chaves, pipeline 1, 48 conexões",
     "K2, E4"),
    ("a economia com 4 threads é exatamente essa", "a CPU do cliente de carga não foi verificada; se ele limitou o Valkey, a "
     "diferença real é maior", "K5"),
    ("a memória poupada reduz a conta", "medimos o used_memory, e não o RSS, e parte da diferença pode ser fixa", "K3"),
)
# (categoria, classificação, em uma frase) — de docs/categorias.md, seção 1
CATEGORIAS = (
    ("Natureza", "Aplicada", "Apoia uma decisão real: migrar um cache do Redis para o Valkey"),
    ("Objetivos", "Explicativa", "Manipulou servidor e threads de E/S e mediu o efeito; não investigou o mecanismo"),
    ("Abordagem", "Quantitativa", "Respostas numéricas, analisadas por testes estatísticos"),
    ("Procedimentos", "Experimento controlado em laboratório", "Fatorial 2 × 2 × 3 em 40 blocos aleatorizados"),
    ("Tempo", "Transversal", "Uma coleta de 7 h 27 min, numa noite, com duas versões fixas"),
    ("Controle", "Experimental, limitado sobre a máquina", "Manipulação, comparação e ordem sorteada; a máquina não é controlada"),
    ("Nível de evidência", "Intermediário", "Um experimento controlado, sem replicação independente: causa dentro deste ambiente"),
)
# (lab, o que veio, como) — de docs/reaproveitamento.md, seção 2
REAPROVEITAMENTO = (
    ("Lab01", "Kanban no GitHub Projects com snapshot por sprint; relatório de qualidade dos dados", "processo e ideia"),
    ("Lab02", "Desenho com tratamentos e GQM; controle da ordem (agora por blocos sorteados); ameaças nos 4 tipos", "método"),
    ("Lab03", "Estrutura do projeto e CI; um só módulo fala com o mundo externo; coleta que retoma; dicionário de dados",
     "estrutura e ideia"),
    ("Lab04", "Testes (Mann-Whitney, Welch, efeitos), motor de simulação de poder, dashboard Streamlit, expectativa antes "
     "dos dados", "código copiado e adaptado"),
    ("Novo no Lab05", "Docker e executor do benchmark, Holm, análise pareada, Q3 com ART-ANOVA, impacto em nós e custo, "
     "7 categorias", "—"),
)
# Seção 8: o que fazer com o resultado — de docs/conclusoes.md, seção 3
RECOMENDACAO = (
    "Conferir com quantas threads de E/S o servidor roda hoje e com quantas pode rodar: é isso que decide se a migração muda o desempenho.",
    "Com as threads ligadas, testar o Valkey no próprio ambiente e com a própria carga: a magnitude medida aqui pode não se repetir.",
    "Com 1 thread, decidir por preço, licença e memória, e não por desempenho.",
    "Num serviço gerenciado, conferir como o provedor configura as threads de E/S de cada motor antes de esperar o ganho.",
)

# As perguntas da seção 4: rótulo -> métrica
PERGUNTAS = {
    "Q1: vazão": "ops_s",
    "Q2: latência p99": "lat_p99_ms",
    "Q2 (descritiva): latência p50": "lat_p50_ms",
    "Q4: memória": "memoria_bytes",
}
SITUACAO_CURTA = {"diferença relevante": "relevante", "diferença pequena demais": "pequena demais",
                  "equivalência prática": "equivalência prática", "inconclusivo": "inconclusivo"}


# --- carregar e formatar (sem Streamlit) ---


def carregar(caminho_config=config.CONFIG_PADRAO) -> dict:
    """Os CSVs da coleta descrita pelo config: `{"cfg", "df", **TABELAS}`; `None` no que não existe.

    `df` é o CSV bruto (`execucoes.csv`); as demais chaves são as tabelas do `analisar`. Nenhum
    arquivo ausente levanta erro: a seção que precisa dele mostra o aviso (`aviso`).
    """
    cfg = config.carregar(caminho_config)
    pasta_analise = analise.pasta_saida(cfg)
    dados = {"cfg": cfg, "df": None}
    csv = executor.caminhos(cfg)["csv"]
    if csv.exists():
        dados["df"] = pd.read_csv(csv)
    for chave, arquivo in TABELAS.items():
        caminho = pasta_analise / arquivo
        dados[chave] = pd.read_csv(caminho) if caminho.exists() else None
    return dados


def aviso(dados: dict, *necessarios) -> str | None:
    """Texto do aviso se falta alguma das tabelas `necessarios` (chaves de `dados`); senão `None`."""
    faltam = [n for n in necessarios if dados.get(n) is None]
    if not faltam:
        return None
    arquivos = ["execucoes.csv" if n == "df" else TABELAS[n] for n in faltam]
    if "df" in faltam:
        comando = COMANDO_COLETA
    elif faltam == ["impacto"]:
        comando = COMANDO_IMPACTO
    else:
        comando = COMANDO_ANALISE
    return f"Faltam arquivos desta seção: {', '.join(arquivos)}. Gere-os com `{comando}` (a partir de `lab05/`)."


def _num(valor, casas: int = 3) -> str:
    return "—" if pd.isna(valor) else f"{valor:.{casas}f}".replace(".", ",")


def _pct(valor, casas: int = 1) -> str:
    return "—" if pd.isna(valor) else _num(100 * valor, casas) + "%"


def _p(valor) -> str:
    """p-valor curto: `< 0,0001` abaixo de 1e-4, senão com 4 casas."""
    if pd.isna(valor):
        return "—"
    return "< 0,0001" if valor < 1e-4 else _num(valor, 4)


def _valor(valor, metrica: str) -> str:
    """Mediana de uma métrica para a tabela: vazão em ops/s com milhar, latência em ms, memória em MiB."""
    if metrica == "ops_s":
        return f"{valor:,.0f}".replace(",", ".")
    if metrica == "memoria_bytes":
        return _num(valor * graficos.ESCALA["memoria_bytes"], 2) + " MiB"
    return _num(valor, 3) + " ms"


def _ordenar(tabela: pd.DataFrame) -> pd.DataFrame:
    """Threads crescentes e cargas na ordem set, get, misto."""
    ordem = tabela["carga"].map({c: i for i, c in enumerate(graficos.CARGAS)})
    return tabela.assign(_o=ordem).sort_values(["io_threads", "_o"] if "io_threads" in tabela else ["_o"]).drop(columns="_o")


def tabela_comparacoes(comparacoes: pd.DataFrame, metrica: str) -> pd.DataFrame:
    """As 6 comparações Valkey × Redis de uma métrica, prontas para mostrar (texto já formatado)."""
    t = _ordenar(comparacoes[comparacoes["metrica"] == metrica])
    return pd.DataFrame({
        "Threads de E/S": t["io_threads"].astype(int).to_numpy(),
        "Carga": t["carga"].map(graficos.NOMES_CARGA).to_numpy(),
        "Mediana Redis": [_valor(v, metrica) for v in t["mediana_redis"]],
        "Mediana Valkey": [_valor(v, metrica) for v in t["mediana_valkey"]],
        "Valkey ÷ Redis": [_num(v) for v in t["razao_medianas"]],
        "IC de 95%": [f"[{_num(a)}; {_num(b)}]" for a, b in zip(t["ic_inf"], t["ic_sup"])],
        "p Holm": [_p(v) for v in t["p_holm"]],
        "Situação": t["situacao"].to_numpy(),
    })


def tabela_q3(q3: pd.DataFrame, detectavel: pd.DataFrame | None = None) -> pd.DataFrame:
    """A Q3 por métrica e carga: o ganho de cada servidor com 4 threads, R com IC, p Holm e situação.

    Com `detectavel` (`q3-diferenca-detectavel.csv`), acrescenta a menor interação detectável.
    """
    t = q3.copy()
    t["_m"] = t["metrica"].map({m: i for i, m in enumerate(graficos.METRICAS_Q3)})
    t["_c"] = t["carga"].map({c: i for i, c in enumerate(graficos.CARGAS)})
    t = t.sort_values(["_m", "_c"])
    saida = pd.DataFrame({
        "Métrica": t["metrica"].map(graficos.NOMES_METRICA).to_numpy(),
        "Carga": t["carga"].map(graficos.NOMES_CARGA).to_numpy(),
        "Valkey 4 ÷ 1 thread": [_num(v, 2) for v in t["razao_valkey"]],
        "Redis 4 ÷ 1 thread": [_num(v, 2) for v in t["razao_redis"]],
        "R (razão das razões)": [_num(v) for v in t["razao_das_razoes"]],
        "IC de 95%": [f"[{_num(a)}; {_num(b)}]" for a, b in zip(t["ic_inf"], t["ic_sup"])],
        "p Holm": [_p(v) for v in t["p_holm"]],
        "Situação": t["situacao"].to_numpy(),
    })
    if detectavel is not None:
        chaves = detectavel.set_index(["metrica", "carga"])["diferenca_detectavel"]
        saida["Interação detectável (R − 1)"] = [_pct(chaves.get((m, c), np.nan)) for m, c in zip(t["metrica"], t["carga"])]
    return saida


def frase_comparacoes(comparacoes: pd.DataFrame, metrica: str) -> str:
    """Uma frase com a faixa da razão Valkey ÷ Redis e a situação, para cada nível de threads."""
    t = comparacoes[comparacoes["metrica"] == metrica]
    partes = []
    for threads, g in t.groupby("io_threads", sort=True):
        situacoes = sorted({SITUACAO_CURTA.get(s, s) for s in g["situacao"]})
        faixa = (f"{_num(g['razao_medianas'].min())}×" if np.isclose(g["razao_medianas"].min(), g["razao_medianas"].max(), atol=5e-4)
                 else f"{_num(g['razao_medianas'].min())}× a {_num(g['razao_medianas'].max())}×")
        partes.append(f"com {int(threads)} thread{'s' if threads > 1 else ''} de E/S, Valkey ÷ Redis fica em {faixa} ({', '.join(situacoes)})")
    texto = "; ".join(partes)
    return texto[:1].upper() + texto[1:] + "." if texto else ""


def frase_q3(q3: pd.DataFrame, detectavel: pd.DataFrame | None) -> str:
    """Uma frase com a faixa de R em cada métrica da Q3, a situação e a interação detectável."""
    partes = []
    for metrica in graficos.METRICAS_Q3:
        g = q3[q3["metrica"] == metrica]
        if g.empty:
            continue
        partes.append(f"{graficos.NOMES_METRICA[metrica].lower()}: R de {_num(g['razao_das_razoes'].min(), 2)} a "
                      f"{_num(g['razao_das_razoes'].max(), 2)}")
    situacoes = sorted({SITUACAO_CURTA.get(s, s) for s in q3["situacao"]})
    texto = "; ".join(partes)
    texto = texto[:1].upper() + texto[1:] + f" ({', '.join(situacoes)} nas {len(q3)} linhas)."
    if detectavel is not None and detectavel["diferenca_detectavel"].notna().any():
        texto += (f" Com {int(detectavel['n_por_celula'].min())} repetições por célula, a interação detectável (80% de poder) "
                  f"fica entre {_pct(detectavel['diferenca_detectavel'].min())} e {_pct(detectavel['diferenca_detectavel'].max())}.")
    return texto


def frase_dados(df: pd.DataFrame) -> str:
    """Uma frase com o CV mediano e a deriva entre blocos da vazão."""
    cv = df.groupby(graficos.CHAVES)["ops_s"].agg(lambda s: s.std() / s.mean())
    rel = graficos.relativos(df, "ops_s").groupby(df["repeticao"]).median()
    return (f"O CV mediano da vazão é de {_pct(cv.median())} (máximo {_pct(cv.max())}), e a mediana relativa por bloco "
            f"fica entre {_num(rel.min())} e {_num(rel.max())}: não há deriva da máquina na coleta.")


def _dinheiro(valor) -> str:
    return "—" if pd.isna(valor) else "US$ " + f"{valor:,.0f}".replace(",", ".")


def _faixa(minimo: float, maximo: float, formato) -> str:
    """'a' quando o mínimo e o máximo coincidem no formato; senão 'a a b'."""
    a, b = formato(minimo), formato(maximo)
    return a if a == b else f"{a} a {b}"


def _faixa_nos(nos_a_menos: pd.Series) -> str:
    """Faixa de nós a menos com o Valkey; negativo quer dizer que ele pede mais."""
    lo, hi = int(nos_a_menos.min()), int(nos_a_menos.max())
    if lo >= 0:
        return f"{_faixa(lo, hi, str)} nó{'s' if hi != 1 else ''} a menos"
    if hi <= 0:
        return f"{_faixa(-hi, -lo, str)} nó{'s' if lo != -1 else ''} a mais"
    return f"de {-lo} nó(s) a mais a {hi} a menos"


def tabela_impacto(tabela: pd.DataFrame) -> pd.DataFrame:
    """Nós e custo por mês com cada servidor, por combinação, a partir do `impacto.csv` (só a vazão).

    Os nós do Valkey mostram pior / central / melhor quando os três casos diferem.
    """
    vazao = tabela[tabela["metrica"] == "ops_s"]
    linhas = []
    for (threads, carga), g in vazao.groupby(["io_threads", "carga"]):
        caso = g.set_index("caso")
        central = caso.loc["central"]
        nos = [int(caso.loc[c, "nos_valkey"]) for c in ("pior", "central", "melhor")]
        linhas.append({
            "io_threads": threads, "carga": carga,
            "Threads de E/S": int(threads),
            "Carga": graficos.NOMES_CARGA.get(carga, carga),
            "Valkey ÷ Redis": _num(central["razao"]),
            "Nós Redis": int(central["nos_redis"]),
            "Nós Valkey": str(nos[0]) if len(set(nos)) == 1 else " / ".join(map(str, nos)),
            "Custo Redis (por mês)": _dinheiro(central["custo_redis_usd_mes"]),
            "Custo Valkey (por mês)": _dinheiro(central["custo_valkey_usd_mes"]),
            "Economia": _pct(central["economia_total_fracao"]),
        })
    return _ordenar(pd.DataFrame(linhas)).drop(columns=["io_threads", "carga"]).reset_index(drop=True)


def frase_impacto(tabela: pd.DataFrame, cenario: dict = impacto.CENARIO) -> str:
    """O impacto em nós e custo, por nível de threads, no caso central, e a memória por milhão de chaves."""
    central = tabela[tabela["caso"] == "central"]
    vazao = central[central["metrica"] == "ops_s"]
    milhoes = cenario["carga_ops_s"] / 1e6
    partes = []
    for threads, g in sorted(vazao.groupby("io_threads"), key=lambda par: -par[0]):   # mais threads primeiro
        economia = _faixa(g["economia_total_fracao"].min(), g["economia_total_fracao"].max(), _pct)
        partes.append(f"com {int(threads)} thread{'s' if threads > 1 else ''} de E/S, o Valkey pediria "
                      f"{_faixa_nos(g['nos_a_menos'])} e custaria {economia} menos por mês")
    texto = (f"Numa carga de {_num(milhoes, 0)} milhões de operações por segundo, em nós {cenario['no']} "
             f"({cenario['regiao']}) no preço público: " + "; ".join(partes) + ".")
    memoria = central[central["metrica"] == "memoria_bytes"]
    if not memoria.empty:
        texto += (f" Na memória, o Valkey usa {_faixa(memoria['memoria_poupada_fracao'].min(), memoria['memoria_poupada_fracao'].max(), _pct)} "
                  f"menos, cerca de {_num(1000 * memoria['gb_a_menos_por_milhao_chaves'].median(), 0)} MB a menos por milhão de chaves.")
    return texto


def frase_conclusao(comparacoes: pd.DataFrame) -> str:
    """A resposta à pergunta principal, com as faixas lidas do `comparacoes.csv`."""
    def faixa(metrica, threads, transforma):
        g = comparacoes[(comparacoes["metrica"] == metrica) & (comparacoes["io_threads"] == threads)]
        valores = transforma(g["razao_medianas"])
        return _faixa(valores.min(), valores.max(), lambda v: _pct(v, 1))

    um_lento = faixa("ops_s", 1, lambda r: 1 - r)
    quatro_rapido = faixa("ops_s", 4, lambda r: r - 1)
    quatro_p99 = faixa("lat_p99_ms", 4, lambda r: 1 - r)
    memoria = comparacoes[comparacoes["metrica"] == "memoria_bytes"]["razao_medianas"]
    return (f"Depende das threads de E/S. Com 1 thread, não muda na prática: o Valkey fica {um_lento} mais lento na vazão, "
            f"abaixo do limiar de 5%. Com 4 threads, muda muito: o Valkey atende {quatro_rapido} mais operações por segundo, "
            f"com p99 {quatro_p99} menor. Em qualquer configuração, usa {_faixa(1 - memoria.max(), 1 - memoria.min(), _pct)} "
            "menos memória. Tudo vale para o ambiente do grupo, e não foi medido em produção.")


# --- peças de interface ---

CSS = """
<style>
div.lab05 table { border-collapse: collapse; margin: .6rem 0; font-size: .95rem; }
div.lab05 th, div.lab05 td { border: 1px solid rgba(128,128,128,.4); padding: .4rem .7rem; text-align: left; vertical-align: top; }
div.lab05 th { background: rgba(128,128,128,.12); }
div.leitura { border-left: 4px solid #2e86ab; background: rgba(46,134,171,.07); padding: .6rem 1rem;
              border-radius: 4px; line-height: 1.55; margin: .4rem 0 1rem; }
div.topo { background: #1f2430; color: #fff; padding: 1rem 1.4rem; border-radius: 8px; margin-bottom: .6rem; }
div.topo h1 { color: #fff; font-size: 1.6rem; margin: 0 0 .3rem; padding: 0; }
div.topo p { margin: .15rem 0; opacity: .9; }
div.topo a { color: #fff; font-weight: 600; margin-right: 1.2rem; }
div.indice a { margin-right: 1rem; }
</style>
"""


def _grafico(figura) -> None:
    st.plotly_chart(figura, theme=None, width="stretch")


def _leitura(texto: str, rotulo: str = "Leitura do grupo") -> None:
    """O texto curto do grupo junto de cada seção, sempre visível."""
    st.markdown(f'<div class="leitura"><strong>{escape(rotulo)}.</strong> {escape(texto)}</div>', unsafe_allow_html=True)


def _como_ler(texto: str) -> None:
    with st.expander("Como ler este gráfico"):
        st.write(texto)


def _secao(ancora: str) -> None:
    st.divider()
    st.header(TITULOS[ancora], anchor=ancora)


def _aviso(dados: dict, *necessarios) -> bool:
    """Mostra o aviso e devolve `True` se falta algum dos arquivos (a seção para por aí, sem erro)."""
    texto = aviso(dados, *necessarios)
    if texto:
        st.warning(texto)
    return texto is not None


def topo(dados: dict) -> None:
    """Título, integrantes, links e índice."""
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        f"""<div class="topo"><h1>{escape(TITULO)}</h1>
<p>{escape(" · ".join(INTEGRANTES))}</p>
<p><a href="{LINK_DASHBOARD}">Dashboard publicado</a><a href="{LINK_KANBAN}">Kanban (GitHub Projects)</a><a href="{LINK_REPOSITORIO}">Repositório</a></p></div>""",
        unsafe_allow_html=True,
    )
    indice = "".join(f'<a href="#{ancora}">{escape(titulo)}</a>' for ancora, titulo in SECOES)
    st.markdown(f'<div class="indice">{indice}</div>', unsafe_allow_html=True)
    st.caption(
        "Este painel só lê os CSVs já gravados: abrir a página nunca roda o benchmark. "
        "As seções 1 a 5 mostram o método e os resultados; as seções 6 a 10, o impacto, os limites e as conclusões."
    )


def secao_software() -> None:
    _secao("software")
    st.markdown(
        "O Lab05 compara o **Redis 8.10.3** e o **Valkey 9.1.3**, duas imagens oficiais do Docker Hub. O Valkey nasceu em "
        "março de 2024 como um *fork* do Redis 7.2, criado pela Linux Foundation depois que o Redis mudou de licença, e os "
        "dois evoluem de forma independente desde então."
    )
    st.markdown(_tabela_html(("Critério", "Redis", "Valkey"), CRITERIOS), unsafe_allow_html=True)
    st.caption(f"Números, fontes, datas de acesso e limitações de cada indicador: [software]({LINK_SOFTWARE}).")
    st.markdown("**Pergunta principal:** migrar do Redis para o Valkey muda o desempenho de um cache?")
    st.markdown(
        '<div class="lab05"><table><tr><th>Pergunta</th><th>Texto</th><th>Métrica</th></tr>'
        "<tr><td>Q1</td><td>A vazão difere entre os dois servidores?</td><td>ops/s</td></tr>"
        "<tr><td>Q2</td><td>A latência de cauda difere?</td><td>p99 (o p50 é descritivo)</td></tr>"
        "<tr><td>Q3</td><td>A diferença depende do uso de <em>threads</em> de E/S?</td><td>interação servidor × threads, em ops/s e p99</td></tr>"
        "<tr><td>Q4</td><td>O uso de memória para o mesmo conjunto de chaves difere?</td><td>memória usada</td></tr></table></div>",
        unsafe_allow_html=True,
    )
    st.caption(f"Hipóteses e expectativa do grupo, escritas antes da coleta: [cenário]({LINK_CENARIO}).")


def secao_medicao(dados: dict) -> None:
    _secao("medicao")
    df = dados["df"]
    plano = (f"{len(df)} execuções ({df['repeticao'].nunique()} repetições de cada uma das "
             f"{df.groupby(graficos.CHAVES).ngroups} combinações)") if df is not None else "480 execuções (40 repetições de cada uma das 12 combinações)"
    st.markdown(
        "Um benchmark local: o servidor roda num contêiner Docker (sobre WSL2, num notebook) e o `memtier_benchmark` 2.6.1, "
        "o mesmo cliente para os dois, gera a carga. Cada execução sobe um contêiner novo, aquece 10 s, mede 30 s e lê a "
        "memória; o cliente usa 4 threads × 12 clientes, valores de 100 bytes e 100.000 chaves."
    )
    st.markdown(
        f"A coleta tem {plano}: 2 servidores × 1 ou 4 threads de E/S × 3 cargas (só SET, só GET e 80% GET com 20% SET). "
        "Cada repetição é um bloco com as 12 combinações em ordem sorteada (semente 42), para que qualquer mudança lenta "
        "da máquina atinja todas por igual."
    )
    st.caption(f"Detalhes: [protocolo de execução]({LINK_PROTOCOLO}), [plano de análise]({LINK_PLANO}) e "
               f"[ameaças à validade]({LINK_AMEACAS}).")


@st.fragment
def secao_dados(dados: dict) -> None:
    _secao("dados")
    if _aviso(dados, "df", "comparacoes"):
        return
    df, comparacoes = dados["df"], dados["comparacoes"]
    colunas = st.columns(3)
    for coluna, (rotulo, valor, detalhe) in zip(colunas * 2, graficos.destaques(df, comparacoes)):
        coluna.metric(rotulo, valor, detalhe, delta_color="off", border=True)
    _leitura(frase_dados(df))
    metricas = st.multiselect("Métricas do G1", graficos.METRICAS, default=graficos.METRICAS,
                              format_func=lambda m: graficos.NOMES_METRICA[m], key="g1_metricas")
    if metricas:
        _grafico(graficos.g1(df, metricas))
    else:
        st.info("Escolha ao menos uma métrica.")
    _como_ler(graficos.TEXTOS["g1"])
    _grafico(graficos.g2(df))
    _como_ler(graficos.TEXTOS["g2"])


@st.fragment
def secao_q1_q2_q4(dados: dict) -> None:
    _secao("q1-q2-q4")
    if _aviso(dados, "comparacoes"):
        return
    comparacoes = dados["comparacoes"]
    rotulo = st.segmented_control("Pergunta", list(PERGUNTAS), default=next(iter(PERGUNTAS)), key="pergunta") or next(iter(PERGUNTAS))
    metrica = PERGUNTAS[rotulo]
    _leitura(frase_comparacoes(comparacoes, metrica))
    _grafico(graficos.g3(comparacoes, (metrica,)))
    _como_ler(graficos.TEXTOS["g3"])
    st.dataframe(tabela_comparacoes(comparacoes, metrica), hide_index=True, width="stretch")
    st.caption(
        "Razão e IC de 95% sobre as medianas das 40 execuções de cada lado (*bootstrap*); teste principal Mann-Whitney, com "
        "Holm entre as 6 comparações de cada pergunta. Diferença relevante: IC inteiro fora de [0,95; 1,05]. "
        f"Tabelas completas e interpretação: [resultados]({LINK_RESULTADOS})."
    )


@st.fragment
def secao_q3(dados: dict) -> None:
    _secao("q3")
    if _aviso(dados, "df", "q3"):
        return
    df, q3 = dados["df"], dados["q3"]
    _leitura(frase_q3(q3, dados["q3_detectavel"]))
    _grafico(graficos.g4(df))
    _como_ler(graficos.TEXTOS["g4"])
    st.dataframe(tabela_q3(q3, dados["q3_detectavel"]), hide_index=True, width="stretch")
    st.caption(
        "R = (Valkey 4 ÷ Valkey 1) ÷ (Redis 4 ÷ Redis 1), nas medianas; R = 1 é sem interação, e a interação é relevante se "
        "R sai de [0,95; 1,05]. Teste: ART-ANOVA no log, por carga, com Holm entre as 3 cargas."
    )


def _tabela_html(cabecalho: tuple, linhas) -> str:
    """Tabela pequena e estática, com o mesmo estilo das tabelas da seção 1."""
    cab = "".join(f"<th>{escape(c)}</th>" for c in cabecalho)
    corpo = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in linha) + "</tr>" for linha in linhas)
    return f'<div class="lab05"><table><tr>{cab}</tr>{corpo}</table></div>'


def secao_impacto(dados: dict) -> None:
    _secao("impacto")
    if _aviso(dados, "impacto"):
        return
    tabela = dados["impacto"]
    _leitura(frase_impacto(tabela))
    st.dataframe(tabela_impacto(tabela), hide_index=True, width="stretch")
    st.caption(
        "Caso central (razão de medianas); os nós do Valkey mostram pior / central / melhor quando o IC muda o número. "
        "Um nó rende o que o contêiner rendeu na coleta, sem folga, réplica nem limite de memória: é um mínimo teórico para "
        "comparar os servidores, e não um dimensionamento. Na AWS o nó com Valkey custa 20% menos, o que não depende do "
        f"experimento. Cenário, preços com fonte e a separação entre desempenho e preço: [impacto]({LINK_IMPACTO})."
    )


def secao_limites() -> None:
    _secao("limites")
    st.markdown("Os números da seção 6 valem só nas condições deste estudo. **Não se pode afirmar que...**")
    st.markdown(_tabela_html(("...", "Por quê", "Ameaça"), LIMITES), unsafe_allow_html=True)
    st.caption(f"Lista completa em [impacto]({LINK_IMPACTO}), seção 6; cada código de ameaça (C, I, K, E) está em "
               f"[ameaças à validade]({LINK_AMEACAS}).")


def secao_conclusoes(dados: dict) -> None:
    _secao("conclusoes")
    st.markdown("**Migrar do Redis para o Valkey muda o desempenho de um cache?**")
    if not _aviso(dados, "comparacoes"):
        _leitura(frase_conclusao(dados["comparacoes"]), rotulo="Resposta")
    st.markdown("**O que fazer com isso**")
    st.markdown("\n".join(f"{i}. {texto}" for i, texto in enumerate(RECOMENDACAO, start=1)))
    st.caption("A maior surpresa foi o tamanho da vantagem com 4 threads, cerca de três vezes o que o grupo esperava; "
               "o estudo não testou por que o Valkey ganha mais com threads. Expectativa × resultado, limitações e estudos "
               f"futuros: [conclusões]({LINK_CONCLUSOES}).")


def secao_categorias() -> None:
    _secao("categorias")
    st.markdown(_tabela_html(("Categoria", "Classificação", "Em uma frase"), CATEGORIAS), unsafe_allow_html=True)
    st.caption("A randomização sustenta uma conclusão de causa dentro do ambiente do grupo; ela não diz nada sobre outro "
               f"ambiente. Justificativa de cada categoria e a força de cada afirmação: [categorias]({LINK_CATEGORIAS}).")


def secao_reaproveitamento() -> None:
    _secao("reaproveitamento")
    st.markdown("Dos labs anteriores vieram código, método e processo, e nenhum dado. O código foi copiado, e não importado, "
                "para cada laboratório rodar sozinho.")
    st.markdown(_tabela_html(("Lab", "O que veio", "Como"), REAPROVEITAMENTO), unsafe_allow_html=True)
    st.caption(f"De onde veio cada item, para onde foi e o que mudou: [reaproveitamento]({LINK_REAPROVEITAMENTO}).")


@st.cache_data(show_spinner=False, ttl=60)
def _dados(caminho_config: str) -> dict:
    return carregar(caminho_config)


def main() -> None:
    st.set_page_config(page_title=TITULO, page_icon="📊", layout="wide")
    dados = _dados(str(config.CONFIG_PADRAO))
    topo(dados)
    secao_software()
    secao_medicao(dados)
    secao_dados(dados)
    secao_q1_q2_q4(dados)
    secao_q3(dados)
    secao_impacto(dados)
    secao_limites()
    secao_conclusoes(dados)
    secao_categorias()
    secao_reaproveitamento()


if __name__ == "__main__":
    main()
