"""Testes do impacto (`lab05/impacto.py`, S03-02): casos conhecidos, casos de borda e a coleta versionada."""

import re
import shutil
from pathlib import Path

import pandas as pd
import pytest
import yaml

from lab05 import __main__ as principal
from lab05 import config, impacto

RAIZ = Path(__file__).resolve().parent.parent
ANALISE = RAIZ / "dados" / "brutos" / "analise"
CENARIO = {"carga_ops_s": 1_000_000, "provedor": "p", "regiao": "r", "no": "n", "horas_mes": 100, "chaves": 100_000}


def precos(redis=1.0, valkey=1.0) -> pd.DataFrame:
    return pd.DataFrame([{"provedor": "p", "regiao": "r", "no": "n", "servidor": s, "usd_por_no_hora": v,
                          "fonte": "https://exemplo", "data_acesso": "02/12/2026"} for s, v in (("redis", redis), ("valkey", valkey))])


def comparacao(razao=1.0, ic=None, metrica="ops_s", situacao="diferença relevante", mediana_redis=100_000.0) -> pd.DataFrame:
    baixo, alto = ic or (razao, razao)
    return pd.DataFrame([{"metrica": metrica, "io_threads": 4, "carga": "get", "mediana_redis": mediana_redis,
                          "razao_medianas": razao, "ic_inf": baixo, "ic_sup": alto, "situacao": situacao}])


def casos(tabela) -> dict:
    return {linha["caso"]: linha for _, linha in tabela.iterrows()}


# --- casos conhecidos ---


def test_razao_1_com_o_mesmo_preco_nao_muda_nada():
    t = impacto.calcular(comparacao(1.0), precos(), CENARIO)
    assert list(t["caso"]) == list(impacto.CASOS) and list(t.columns) == impacto.COLUNAS
    for _, linha in t.iterrows():
        assert linha["nos_redis"] == linha["nos_valkey"] == 10 and linha["nos_a_menos"] == 0
        assert linha["economia_total_usd_mes"] == 0 and linha["capacidade_poupada_fracao"] == 0


def test_razao_2_corta_os_nos_pela_metade():
    linha = casos(impacto.calcular(comparacao(2.0), precos(), CENARIO))["central"]
    assert (linha["nos_redis"], linha["nos_valkey"], linha["nos_a_menos"]) == (10, 5, 5)
    assert linha["custo_redis_usd_mes"] == 1000 and linha["custo_valkey_usd_mes"] == 500
    assert linha["economia_total_fracao"] == 0.5 and linha["capacidade_poupada_fracao"] == 0.5


def test_valkey_mais_lento_da_impacto_negativo():
    linha = casos(impacto.calcular(comparacao(0.5), precos(), CENARIO))["central"]
    assert (linha["nos_valkey"], linha["nos_a_menos"]) == (20, -10)
    assert linha["economia_total_usd_mes"] == -1000 and linha["capacidade_poupada_fracao"] == -1


def test_os_tres_casos_usam_o_ic_inteiro():
    t = casos(impacto.calcular(comparacao(1.25, ic=(1.0, 2.0)), precos(), CENARIO))
    assert [t[c]["razao"] for c in impacto.CASOS] == [1.0, 1.25, 2.0]
    assert [t[c]["nos_valkey"] for c in impacto.CASOS] == [10, 8, 5]


def test_nos_sao_arredondados_para_cima_sem_erro_de_ponto_flutuante():
    assert impacto.nos(1_000_000, 100_000) == 10 and impacto.nos(1_000_001, 100_000) == 11
    assert impacto.nos(0.3, 0.1) == 3


def test_economia_de_desempenho_e_de_preco_somam_o_total():
    linha = casos(impacto.calcular(comparacao(2.0), precos(redis=1.0, valkey=0.8), CENARIO))["central"]
    assert linha["economia_desempenho_usd_mes"] == 500 and linha["economia_preco_usd_mes"] == pytest.approx(100)
    assert linha["economia_total_usd_mes"] == pytest.approx(600)


def test_so_o_preco_menor_ja_gera_economia():
    linha = casos(impacto.calcular(comparacao(1.0), precos(redis=1.0, valkey=0.8), CENARIO))["central"]
    assert linha["economia_desempenho_usd_mes"] == 0 and linha["economia_total_fracao"] == pytest.approx(0.2)


# --- casos de borda ---


def test_inconclusivo_vira_um_limite():
    t = impacto.calcular(comparacao(1.0, ic=(0.8, 1.25), situacao="inconclusivo"), precos(), CENARIO)
    linha = casos(t)["central"]
    assert linha["limite_diferenca"] == pytest.approx(0.25)
    # nos extremos do IC: 13 nós (3 a mais) ou 8 (2 a menos); o limite é o maior em módulo
    assert linha["limite_desempenho_usd_mes"] == 300
    assert impacto.frase_limite(linha) == ("se existir diferença, ela é menor que 25,0%, o que equivale a no máximo "
                                           "US$ 300 por mês pelo desempenho")


@pytest.mark.parametrize("situacao", ["diferença relevante", "diferença pequena demais", "equivalência prática"])
def test_so_o_inconclusivo_tem_limite(situacao):
    t = impacto.calcular(comparacao(1.1, situacao=situacao), precos(), CENARIO)
    assert t["limite_diferenca"].isna().all() and t["limite_desempenho_usd_mes"].isna().all()


def test_memoria_relevante_vira_gb_por_milhao_de_chaves():
    c = comparacao(0.8, ic=(0.75, 0.9), metrica="memoria_bytes", mediana_redis=100_000_000.0)
    t = casos(impacto.calcular(c, precos(), CENARIO))
    # 20 MB a menos em 100 mil chaves = 200 MB = 0,2 GB por milhão; o pior caso é a razão mais alta
    assert t["central"]["gb_a_menos_por_milhao_chaves"] == pytest.approx(0.2)
    assert [t[x]["razao"] for x in impacto.CASOS] == [0.9, 0.8, 0.75]
    assert pd.isna(t["central"]["nos_valkey"]) and pd.isna(t["central"]["economia_total_usd_mes"])


def test_memoria_sem_diferenca_relevante_e_latencia_ficam_de_fora():
    c = pd.concat([comparacao(0.99, metrica="memoria_bytes", situacao="diferença pequena demais"),
                   comparacao(0.6, metrica="lat_p99_ms")])
    t = impacto.calcular(c, precos(), CENARIO)
    assert t.empty and list(t.columns) == impacto.COLUNAS


@pytest.mark.parametrize("estragar", [
    lambda p: p[p["servidor"] == "redis"],
    lambda p: pd.concat([p, p]),
    lambda p: p.assign(fonte=None),
    lambda p: p.assign(data_acesso=None),
    lambda p: p.assign(usd_por_no_hora=0.0),
])
def test_preco_incompleto_ou_sem_fonte_e_recusado(estragar):
    with pytest.raises(ValueError, match="preço"):
        impacto.calcular(comparacao(), estragar(precos()), CENARIO)


def test_carga_ou_razao_invalidas_sao_recusadas():
    with pytest.raises(ValueError, match="carga"):
        impacto.calcular(comparacao(), precos(), {**CENARIO, "carga_ops_s": 0})
    with pytest.raises(ValueError, match="razão"):
        impacto.calcular(comparacao(1.0, ic=(0.0, 1.0)), precos(), CENARIO)


def test_sem_a_tabela_de_precos_o_erro_diz_de_onde_ela_vem(tmp_path):
    with pytest.raises(FileNotFoundError, match="S03-01"):
        impacto.carregar_precos(tmp_path / "precos.csv")


# --- as entradas e a saída versionadas ---


@pytest.fixture(scope="module")
def versionado():
    cfg = config.carregar()
    cenario = {**impacto.CENARIO, "chaves": cfg["cliente"]["chaves"]}
    comparacoes = pd.read_csv(ANALISE / "comparacoes.csv")
    return impacto.calcular(comparacoes, impacto.carregar_precos(RAIZ / impacto.PRECOS), cenario)


def test_todo_preco_tem_fonte_e_esta_no_documento_da_s03_01():
    tabela = impacto.carregar_precos(RAIZ / impacto.PRECOS)
    documento = (RAIZ / "docs" / "impacto-fontes.md").read_text(encoding="utf-8")
    assert tabela["fonte"].str.startswith("https://").all() and tabela["data_acesso"].notna().all()
    for linha in tabela.itertuples(index=False):
        valor = f"{linha.usd_por_no_hora:g}".replace(".", ",")
        assert re.search(rf"^\| {valor} \| USD por nó-hora \|.*{re.escape(linha.fonte)}", documento, re.M), (linha.no, linha.servidor)


def test_a_carga_de_referencia_tem_fonte_no_documento_da_s03_01():
    documento = (RAIZ / "docs" / "impacto-fontes.md").read_text(encoding="utf-8")
    assert impacto.CENARIO["fonte_carga"] in documento and impacto.CENARIO["carga_ops_s"] == 6_000_000


def test_o_impacto_csv_versionado_e_o_que_o_codigo_calcula(versionado, tmp_path):
    novo = impacto.gravar(versionado, tmp_path)
    pd.testing.assert_frame_equal(pd.read_csv(novo), pd.read_csv(ANALISE / "impacto.csv"), rtol=1e-9)


def test_a_coleta_da_36_linhas_e_a_vazao_com_4_threads_pede_menos_nos(versionado):
    assert len(versionado) == 36 and set(versionado["metrica"]) == {"ops_s", "memoria_bytes"}
    vazao = versionado[versionado["metrica"] == "ops_s"]
    quatro, uma = vazao[vazao["io_threads"] == 4], vazao[vazao["io_threads"] == 1]
    assert (quatro["nos_a_menos"] > 0).all() and (uma["nos_a_menos"] <= 0).all()
    assert (versionado["gb_a_menos_por_milhao_chaves"].dropna() > 0).all()


def test_a_razao_das_razoes_da_q3_e_a_razao_com_4_threads_sobre_a_com_1(versionado):
    central = versionado[(versionado["metrica"] == "ops_s") & (versionado["caso"] == "central")]
    razao = central.pivot(index="carga", columns="io_threads", values="razao")
    q3 = pd.read_csv(ANALISE / "q3.csv")
    r = q3[q3["metrica"] == "ops_s"].set_index("carga")["razao_das_razoes"]
    pd.testing.assert_series_equal(razao[4] / razao[1], r.loc[razao.index], check_names=False, rtol=1e-12)


# --- o subcomando `impacto` ---


def _config_temporario(tmp_path) -> Path:
    cfg = {k: v for k, v in config.carregar().items() if k != "pasta"}
    caminho = tmp_path / "config.yaml"
    caminho.write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")
    return caminho


def test_subcomando_grava_o_impacto_na_pasta_da_analise(tmp_path, capsys):
    caminho = _config_temporario(tmp_path)
    for origem in (impacto.PRECOS, Path("dados/brutos/analise/comparacoes.csv")):
        (tmp_path / origem).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(RAIZ / origem, tmp_path / origem)
    assert principal.main(["--config", str(caminho), "impacto"]) == 0
    assert "impacto.csv" in capsys.readouterr().out
    assert len(pd.read_csv(tmp_path / "dados" / "brutos" / "analise" / "impacto.csv")) == 36


def test_subcomando_sem_comparacoes_pede_o_analisar(tmp_path):
    with pytest.raises(SystemExit, match="analisar"):
        principal.main(["--config", str(_config_temporario(tmp_path)), "impacto"])
