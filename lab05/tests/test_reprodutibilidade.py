"""Comparação dos CSVs regenerados com os versionados (S03-06)."""

import pandas as pd

from lab05 import reprodutibilidade as rep


def _tabela(p=3.641099694757774e-141, situacao="diferença relevante"):
    return pd.DataFrame({"metrica": ["ops_s"], "p": [p], "situacao": [situacao], "n": [40]})


def test_ruido_de_ponto_flutuante_nao_conta():
    # caso real do q3.csv: o p da ANOVA de sensibilidade muda na 12ª casa significativa
    assert rep.diferencas(_tabela(), _tabela(p=3.641099694758391e-141)) == []


def test_numero_que_muda_de_verdade_conta():
    problemas = rep.diferencas(_tabela(), _tabela(p=3.7e-141))
    assert len(problemas) == 1 and problemas[0].startswith("p, linha 2")


def test_texto_tem_de_ser_identico():
    problemas = rep.diferencas(_tabela(), _tabela(situacao="inconclusivo"))
    assert len(problemas) == 1 and problemas[0].startswith("situacao")


def test_nan_dos_dois_lados_e_igual():
    a = pd.DataFrame({"limite": [float("nan"), 1.0]})
    assert rep.diferencas(a, a.copy()) == []


def test_colunas_ou_linhas_diferentes():
    assert "colunas diferentes" in rep.diferencas(_tabela(), _tabela().drop(columns="n"))[0]
    assert "número de linhas" in rep.diferencas(_tabela(), pd.concat([_tabela(), _tabela()]))[0]


def test_main_confere_cada_csv_contra_o_versionado(monkeypatch, tmp_path, capsys):
    _tabela().to_csv(tmp_path / "igual.csv", index=False)
    _tabela(situacao="inconclusivo").to_csv(tmp_path / "mudou.csv", index=False)
    monkeypatch.setattr(rep, "versionado", lambda caminho: _tabela())
    assert rep.main(tmp_path) == 1
    saida = capsys.readouterr().out
    assert "igual.csv: igual" in saida and "mudou.csv: 1 diferença(s)" in saida


def test_main_sem_csv_pede_o_comando_unico(tmp_path, capsys):
    assert rep.main(tmp_path) == 1
    assert "rode `python -m lab05` antes" in capsys.readouterr().err
