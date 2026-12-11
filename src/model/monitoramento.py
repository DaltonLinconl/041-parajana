"""Comparação de um mês novo com a linha de base gravada na implantação.

Mede se a distribuição do movimento entre as regiões mudou (PSI, índice de estabilidade
populacional) e quantas estações do mês novo não existiam na base.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

#: Leitura usual do PSI: < 0,10 estável; 0,10 a 0,25 atenção; > 0,25 mudança relevante.
PSI_ATENCAO, PSI_ALERTA = 0.10, 0.25


def psi(base: pd.Series, atual: pd.Series, piso: float = 1e-4) -> float:
    """PSI entre duas distribuições de proporções indexadas pela mesma categoria."""
    b, a = base.align(atual, fill_value=0)
    b = np.clip(b / b.sum(), piso, None)
    a = np.clip(a / a.sum(), piso, None)
    return float(((a - b) * np.log(a / b)).sum())


def leitura_psi(valor: float) -> str:
    if valor < PSI_ATENCAO:
        return "estável"
    return "atenção" if valor < PSI_ALERTA else "mudança relevante: reavaliar as regiões"
