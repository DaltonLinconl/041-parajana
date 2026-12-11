"""Classificação de uma estação (nova ou existente) numa região operacional.

Usado pelo notebook 06, pela aplicação Streamlit e pelos testes, para que os três
classifiquem do mesmo jeito.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import joblib
import numpy as np
import pandas as pd
from sklearn.neighbors import KNeighborsClassifier

from src.config import LAT_MAX, LAT_MIN, LNG_MAX, LNG_MIN, MODELO_CLASSIFICADOR, MODELS
from src.model.geo import projetar_km

#: Abaixo desta confiança (fração dos vizinhos na região vencedora) a estação fica na fronteira.
CONFIANCA_FRONTEIRA = 0.8
#: Mais longe que isto da estação existente mais próxima, a posição está fora da rede atual.
DISTANCIA_MAXIMA_KM = 2.0
VIZINHOS = 5

INFO_IMPLANTACAO = MODELS / "implantacao.json"


@dataclass
class Classificacao:
    regiao: str | None
    nome: str | None
    confianca: float
    fronteira: bool
    distancia_estacao_km: float
    situacao: str


def treinar(estacoes: pd.DataFrame) -> KNeighborsClassifier:
    """Ajusta o classificador de vizinhos sobre (x_km, y_km) → região."""
    modelo = KNeighborsClassifier(n_neighbors=VIZINHOS)
    modelo.fit(estacoes[["x_km", "y_km"]].to_numpy(), estacoes["regiao"].to_numpy())
    return modelo


def carregar():
    """Carrega o classificador e os nomes das regiões gravados pelo notebook 06.

    Os arquivos são produzidos por este próprio projeto (models/), não vêm de fora.
    """
    modelo = joblib.load(MODELO_CLASSIFICADOR)
    nomes = json.loads(INFO_IMPLANTACAO.read_text(encoding="utf-8"))["nomes"]
    return modelo, nomes


def classificar(lat: float, lng: float, modelo, nomes: dict[str, str]) -> Classificacao:
    """Diz em que região cai uma posição, com que confiança e se ela está na fronteira."""
    if not (LAT_MIN <= lat <= LAT_MAX and LNG_MIN <= lng <= LNG_MAX):
        return Classificacao(None, None, 0.0, False, float("nan"), "fora da área de operação")

    x, y = projetar_km([lat], [lng])
    ponto = np.column_stack([x, y])
    distancia = float(modelo.kneighbors(ponto, n_neighbors=1)[0][0, 0])
    proba = modelo.predict_proba(ponto)[0]
    regiao = str(modelo.classes_[proba.argmax()])
    confianca = float(proba.max())

    situacao = _situacao(distancia, confianca)
    return Classificacao(
        regiao, nomes.get(regiao), confianca, confianca < CONFIANCA_FRONTEIRA, distancia, situacao
    )


def _situacao(distancia: float, confianca: float) -> str:
    if distancia > DISTANCIA_MAXIMA_KM:
        return "longe da rede atual: região indicativa"
    if confianca < CONFIANCA_FRONTEIRA:
        return "fronteira entre regiões"
    return "ok"


def classificar_lote(lat, lng, modelo, nomes: dict[str, str]) -> pd.DataFrame:
    """Classifica várias posições de uma vez, com as mesmas regras de `classificar`.

    Usado para uma base nova inteira: uma linha por posição, com região, nome, confiança,
    distância à estação de treino mais próxima e situação.
    """
    lat = np.asarray(lat, dtype=float)
    lng = np.asarray(lng, dtype=float)
    x, y = projetar_km(lat, lng)
    pontos = np.column_stack([x, y])
    distancia = modelo.kneighbors(pontos, n_neighbors=1)[0][:, 0]
    proba = modelo.predict_proba(pontos)
    regiao = modelo.classes_[proba.argmax(axis=1)].astype(str)
    confianca = proba.max(axis=1)
    saida = pd.DataFrame(
        {
            "regiao": regiao,
            "nome_regiao": [nomes.get(r) for r in regiao],
            "confianca": confianca,
            "distancia_estacao_km": distancia,
            "situacao": [_situacao(d, c) for d, c in zip(distancia, confianca)],
        }
    )
    fora = ~((lat >= LAT_MIN) & (lat <= LAT_MAX) & (lng >= LNG_MIN) & (lng <= LNG_MAX))
    saida.loc[fora, ["regiao", "nome_regiao"]] = None
    saida.loc[fora, "situacao"] = "fora da área de operação"
    return saida
