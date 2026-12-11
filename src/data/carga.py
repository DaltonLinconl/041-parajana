"""Leitura da camada bruta: as quatro partes do mês numa só tabela."""

from __future__ import annotations

import pandas as pd

from src.config import ARQUIVOS_BRUTOS, COLS_DATA, DTYPES_BRUTO


def carregar_viagens(arquivos=ARQUIVOS_BRUTOS) -> pd.DataFrame:
    """Lê as partes do arquivo mensal e devolve uma tabela com a coluna `arquivo` (1 a 4).

    O Citi Bike divide o mês em partes de até 1 milhão de viagens agrupadas pela estação de
    destino, e não pelo tempo: nenhuma parte sozinha representa o mês, por isso a análise
    sempre lê todas. A coluna `arquivo` permite mostrar esse recorte na EDA.
    """
    partes = []
    for i, caminho in enumerate(arquivos, start=1):
        parte = pd.read_csv(caminho, dtype=DTYPES_BRUTO, parse_dates=COLS_DATA)
        parte["arquivo"] = i
        partes.append(parte)
    return pd.concat(partes, ignore_index=True)
