"""Ponto de entrada do dashboard no Streamlit Community Cloud (S03-06).

No Cloud, o arquivo de entrada é `lab05/streamlit_app.py`. Ele fica nesta pasta, e não em
`lab05/lab05/`, porque o Cloud procura o `requirements.txt` na pasta do arquivo de entrada (ou na
raiz do repositório), e o do Lab05 está aqui.

Ele só roda o `lab05/app.py` como o Streamlit rodaria (`__name__ == "__main__"`), então a página é
a mesma de `python -m lab05 app`. Localmente, continue usando `python -m lab05 app`.
"""

import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent / "lab05" / "app.py"), run_name="__main__")
