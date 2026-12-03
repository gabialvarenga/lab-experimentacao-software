import importlib

import pytest

from lab05 import __main__ as principal

MODULOS = ["ambiente", "executor", "leitura", "validacao", "descritiva", "testes", "poder", "analise", "graficos", "app", "impacto", "reprodutibilidade"]


def test_pacote_e_importavel():
    assert importlib.import_module("lab05").__doc__


@pytest.mark.parametrize("modulo", MODULOS)
def test_modulos_previstos_sao_importaveis(modulo):
    assert importlib.import_module(f"lab05.{modulo}").__doc__


def test_help_sai_com_zero(capsys):
    with pytest.raises(SystemExit) as saida:
        principal.main(["--help"])
    assert saida.value.code == 0
    assert "usage" in capsys.readouterr().out


def _etapas_falsas(monkeypatch, codigo_validar=0):
    """Troca as quatro etapas do comando único por versões que só registram a chamada."""
    chamadas = []
    monkeypatch.setattr(principal, "_validar", lambda cfg: chamadas.append(("validar", cfg.get("nome"))) or codigo_validar)
    monkeypatch.setattr(principal, "_analisar", lambda cfg, simulacoes, comando: chamadas.append(("analisar", simulacoes, comando)) or 0)
    monkeypatch.setattr(principal, "_graficos", lambda cfg, piloto: chamadas.append(("graficos", piloto)) or 0)
    monkeypatch.setattr(principal, "_impacto", lambda cfg: chamadas.append(("impacto",)) or 0)
    return chamadas


def test_sem_subcomando_roda_o_comando_unico_na_ordem(monkeypatch, capsys):
    chamadas = _etapas_falsas(monkeypatch)
    assert principal.main([]) == 0
    assert [c[0] for c in chamadas] == ["validar", "analisar", "graficos", "impacto"]
    assert chamadas[0] == ("validar", None)   # coleta completa: sem nome, execucoes.csv
    assert chamadas[1] == ("analisar", None, "python -m lab05")
    assert "comando único concluído" in capsys.readouterr().out


def test_tudo_repassa_a_coleta_e_as_simulacoes(monkeypatch):
    chamadas = _etapas_falsas(monkeypatch)
    assert principal.main(["tudo", "--piloto", "--simulacoes", "50"]) == 0
    assert chamadas[0] == ("validar", "piloto")
    assert chamadas[1] == ("analisar", 50, "python -m lab05 tudo --piloto --simulacoes 50")
    assert chamadas[2] == ("graficos", True)


def test_tudo_para_se_a_validacao_falha(monkeypatch, capsys):
    chamadas = _etapas_falsas(monkeypatch, codigo_validar=1)
    assert principal.main(["tudo"]) == 1
    assert [c[0] for c in chamadas] == ["validar"]   # coleta com erro não é analisada
    assert "parou em `validar`" in capsys.readouterr().err


def test_graficos_e_impacto_pedem_o_analisar_antes(monkeypatch, tmp_path):
    monkeypatch.setattr(principal.analise, "pasta_saida", lambda cfg: tmp_path)   # sem comparacoes.csv
    monkeypatch.setattr(principal.analise, "ler_coleta", lambda cfg: None)
    for etapa in ("graficos", "impacto"):
        with pytest.raises(SystemExit, match="rode o analisar antes"):
            principal.main([etapa])


@pytest.mark.parametrize("falhas, interrompida, codigo", [([], False, 0), ([("x", "subida", "erro")], False, 1), ([], True, 1)])
def test_executar_repassa_as_opcoes_e_sai_conforme_o_resumo(monkeypatch, falhas, interrompida, codigo):
    recebido = {}

    def executar_falso(cfg):
        recebido.update(cfg)
        return {"falhas": falhas, "interrompida": interrompida}

    monkeypatch.setattr(principal.executor, "executar", executar_falso)
    argv = ["executar", "--repeticoes", "1", "--aquecimento", "2", "--medicao", "5", "--pausa", "1", "--saida", "dados/brutos/exemplo"]
    assert principal.main(argv) == codigo
    assert recebido["plano"]["repeticoes"] == 1 and recebido["saida"] == "dados/brutos/exemplo"
    assert (recebido["cliente"]["aquecimento_s"], recebido["cliente"]["medicao_s"], recebido["cliente"]["pausa_s"]) == (2, 5, 1)


def test_executar_piloto_usa_o_bloco_do_config(monkeypatch):
    recebido = {}
    monkeypatch.setattr(principal.executor, "executar", lambda cfg: recebido.update(cfg) or {"falhas": [], "interrompida": False})
    assert principal.main(["executar", "--piloto"]) == 0
    assert (recebido["plano"]["repeticoes"], recebido["saida"], recebido["nome"]) == (5, "dados/piloto", "piloto")


@pytest.mark.parametrize("erros, codigo", [([], 0), (["erro"], 1)])
def test_validar_grava_o_relatorio_e_sai_conforme_os_erros(monkeypatch, capsys, erros, codigo):
    gravado = {}
    monkeypatch.setattr(principal.validacao, "validar", lambda cfg: principal.validacao.Resultado(erros=list(erros)))
    monkeypatch.setattr(principal.validacao, "escrever_relatorio", lambda cfg, r: gravado.update(cfg=cfg))
    assert principal.main(["validar", "--piloto"]) == codigo
    assert gravado["cfg"]["nome"] == "piloto"
    assert f"{len(erros)} erro(s)" in capsys.readouterr().out


def test_analisar_usa_a_coleta_pedida_e_registra_o_comando(monkeypatch, capsys, tmp_path):
    recebido = {}
    monkeypatch.setattr(principal.analise, "analisar", lambda cfg: recebido.update(cfg=cfg) or {"x": 1})
    monkeypatch.setattr(principal.analise, "gravar", lambda cfg, r, comando: recebido.update(r=r, comando=comando) or tmp_path)
    argv = ["analisar", "--piloto", "--simulacoes", "50"]
    assert principal.main(argv) == 0
    assert recebido["cfg"]["nome"] == "piloto" and recebido["cfg"]["analise"]["simulacoes"] == 50
    assert recebido["cfg"]["analise"]["diferenca_relevante"] == 0.05  # o resto do bloco continua
    assert recebido["comando"] == "python -m lab05 analisar --piloto --simulacoes 50" and recebido["r"] == {"x": 1}
    assert "análise gravada" in capsys.readouterr().out


def test_analisar_sem_simulacoes_mantem_o_config(monkeypatch, tmp_path):
    recebido = {}
    monkeypatch.setattr(principal.analise, "analisar", lambda cfg: recebido.update(cfg=cfg) or {})
    monkeypatch.setattr(principal.analise, "gravar", lambda cfg, r, comando: tmp_path)
    assert principal.main(["analisar"]) == 0
    assert recebido["cfg"]["analise"]["simulacoes"] == 2000
