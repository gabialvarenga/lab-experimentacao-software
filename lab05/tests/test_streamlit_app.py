"""O arquivo de entrada do Streamlit Community Cloud monta a página sem erro (S03-06).

Roda `streamlit_app.py` com o `AppTest` do Streamlit, sobre os CSVs versionados da coleta completa,
como o Cloud faria. Pula se o Streamlit não estiver instalado (ele está no `requirements.txt` e no CI).
"""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

ENTRADA = Path(__file__).resolve().parent.parent / "streamlit_app.py"


def test_arquivo_de_entrada_monta_o_dashboard_sem_excecao():
    app = AppTest.from_file(str(ENTRADA), default_timeout=120).run()
    assert not app.exception, [e.value for e in app.exception]
    assert not app.error, [e.value for e in app.error]   # nenhum st.error na página
    textos = " ".join(m.value for m in app.markdown)
    assert "Redis × Valkey" in textos   # o topo foi montado
    assert "Pergunta principal" in textos   # a primeira seção também
