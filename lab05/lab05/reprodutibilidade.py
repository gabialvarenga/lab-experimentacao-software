"""Confere se os CSVs regenerados pelo comando único batem com os versionados (S03-06).

Uso, a partir de `lab05/`, depois de `python -m lab05`:

    python -m lab05.reprodutibilidade

Compara cada `dados/brutos/analise/*.csv` com a versão do mesmo arquivo no último commit (`git show
HEAD:...`). Uma comparação byte a byte seria estrita demais: a ANOVA de sensibilidade da Q3 dá p da
ordem de 1e-110 a 1e-143, que mudam na 12ª casa significativa com a versão do numpy ou do
statsmodels. Por isso os números são comparados com tolerância relativa (`RTOL`) e o resto (texto,
categorias, situação de cada comparação) tem de ser idêntico. Sai com código 1 se algo difere além
disso.
"""

import io
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PASTA = Path("dados/brutos/analise")
RTOL = 1e-9   # 9 casas significativas: muito abaixo de qualquer valor reportado nos documentos


def diferencas(referencia: pd.DataFrame, novo: pd.DataFrame, rtol: float = RTOL) -> list[str]:
    """O que difere entre duas tabelas: colunas, linhas, texto ou número além de `rtol`. Vazio = iguais."""
    if list(referencia.columns) != list(novo.columns):
        return [f"colunas diferentes: {list(referencia.columns)} × {list(novo.columns)}"]
    if len(referencia) != len(novo):
        return [f"número de linhas diferente: {len(referencia)} × {len(novo)}"]
    problemas = []
    for coluna in referencia.columns:
        a, b = referencia[coluna], novo[coluna]
        if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
            iguais = np.isclose(a.to_numpy(float), b.to_numpy(float), rtol=rtol, atol=0.0, equal_nan=True)
        else:
            iguais = (a.astype(str) == b.astype(str)).to_numpy()
        for linha in np.flatnonzero(~iguais):
            problemas.append(f"{coluna}, linha {linha + 2}: {a.iloc[linha]!r} × {b.iloc[linha]!r}")
    return problemas


def versionado(caminho: Path) -> pd.DataFrame:
    """A tabela como está no último commit (o caminho é relativo a `lab05/`)."""
    texto = subprocess.run(["git", "show", f"HEAD:./{caminho.as_posix()}"], capture_output=True, text=True,
                           encoding="utf-8", check=True).stdout
    return pd.read_csv(io.StringIO(texto))


def main(pasta: Path = PASTA) -> int:
    arquivos = sorted(pasta.glob("*.csv"))
    if not arquivos:
        print(f"nenhum CSV em {pasta}: rode `python -m lab05` antes", file=sys.stderr)
        return 1
    total = 0
    for caminho in arquivos:
        problemas = diferencas(versionado(caminho), pd.read_csv(caminho))
        total += len(problemas)
        print(f"{caminho.name}: {'igual' if not problemas else f'{len(problemas)} diferença(s)'}")
        for problema in problemas[:10]:
            print(f"    {problema}")
    print(f"{len(arquivos)} CSV(s) conferidos com tolerância relativa {RTOL:g}: "
          + ("todos iguais aos versionados" if total == 0 else f"{total} diferença(s)"))
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
