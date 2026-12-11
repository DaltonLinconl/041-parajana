"""Gravação de figuras e das tabelas que as originam.

Os notebooks são versionados sem saída (nbstripout), então toda figura e tabela relevante
precisa ir para o disco. Cada figura é gravada junto com a tabela-fonte, para que o dado
não tenha como divergir do gráfico.
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.config import CSV_DECIMAL, CSV_SEP, IMAGENS, TABLES


def salvar_tabela(df: pd.DataFrame, fase: str, nome: str, index: bool = False) -> None:
    """Grava `reports/tables/<fase>/<nome>.csv` com `;` e vírgula decimal."""
    pasta = TABLES / fase
    pasta.mkdir(parents=True, exist_ok=True)
    df.to_csv(
        pasta / f"{nome}.csv", sep=CSV_SEP, decimal=CSV_DECIMAL, index=index, encoding="utf-8"
    )


def salvar_figura(fig, fase: str, nome: str, dados: pd.DataFrame | None = None) -> None:
    """Grava `docs/imagens/<fase>/<nome>.png` e, se houver, a tabela-fonte da figura."""
    pasta = IMAGENS / fase
    pasta.mkdir(parents=True, exist_ok=True)
    fig.savefig(pasta / f"{nome}.png", dpi=110, bbox_inches="tight")
    if dados is not None:
        salvar_tabela(dados, fase, nome, index=not isinstance(dados.index, pd.RangeIndex))
    plt.show()
