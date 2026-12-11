"""Funções geográficas usadas no notebook 03, no 06 e na aplicação.

A mesma função de projeção precisa ser usada no treino e na classificação de uma estação
nova; por isso ela mora aqui, e não dentro de um notebook.
"""

from __future__ import annotations

import numpy as np

from src.config import LAT_REF, LNG_REF

#: Raio médio da Terra, em km.
RAIO_TERRA_KM = 6371.0088


def projetar_km(lat, lng, lat_ref: float = LAT_REF, lng_ref: float = LNG_REF):
    """Converte latitude e longitude em (x, y) em km a partir de um ponto de referência.

    Projeção equirretangular: em Nova York um grau de longitude mede ~84 km e um de
    latitude ~111 km. Agrupar em graus faria a distância leste-oeste valer menos que a
    norte-sul. Numa área de ~40 km o erro da projeção fica abaixo de 0,1%.
    """
    lat = np.asarray(lat, dtype=float)
    lng = np.asarray(lng, dtype=float)
    km_por_grau = np.pi * RAIO_TERRA_KM / 180
    x = (lng - lng_ref) * km_por_grau * np.cos(np.radians(lat_ref))
    y = (lat - lat_ref) * km_por_grau
    return x, y


def haversine_km(lat1, lng1, lat2, lng2):
    """Distância em linha reta (sobre a esfera) entre dois pontos, em km."""
    lat1, lng1, lat2, lng2 = (
        np.radians(np.asarray(v, dtype=float)) for v in (lat1, lng1, lat2, lng2)
    )
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lng2 - lng1) / 2) ** 2
    )
    return 2 * RAIO_TERRA_KM * np.arcsin(np.sqrt(a))
