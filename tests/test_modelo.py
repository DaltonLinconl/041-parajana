"""Testes das funções que o notebook 06 e a aplicação compartilham."""

import math

import numpy as np
import pandas as pd
import pytest

from src.config import ESTACOES_REGIOES, LAT_REF, LNG_REF, MODELO_CLASSIFICADOR
from src.model.geo import haversine_km, projetar_km
from src.model.monitoramento import leitura_psi, psi


def test_referencia_projeta_na_origem():
    x, y = projetar_km([LAT_REF], [LNG_REF])
    assert abs(x[0]) < 1e-9 and abs(y[0]) < 1e-9


def test_um_grau_de_latitude_tem_111_km():
    _, y = projetar_km([LAT_REF + 1], [LNG_REF])
    assert y[0] == pytest.approx(111.2, abs=0.1)


def test_projecao_bate_com_haversine_em_nova_york():
    # Times Square → Prospect Park: ~9,6 km
    lat = np.array([40.7580, 40.6727])
    lng = np.array([-73.9855, -73.9701])
    x, y = projetar_km(lat, lng)
    reta = math.hypot(x[1] - x[0], y[1] - y[0])
    assert reta == pytest.approx(haversine_km(lat[0], lng[0], lat[1], lng[1]), rel=0.002)


def test_psi_de_distribuicoes_iguais_e_zero():
    s = pd.Series({"A": 0.5, "B": 0.3, "C": 0.2})
    assert psi(s, s) == pytest.approx(0)
    assert leitura_psi(0.0) == "estável"


def test_psi_detecta_mudanca():
    base = pd.Series({"A": 0.5, "B": 0.3, "C": 0.2})
    atual = pd.Series({"A": 0.2, "B": 0.3, "C": 0.5})
    assert psi(base, atual) > 0.25


@pytest.mark.skipif(not MODELO_CLASSIFICADOR.exists(), reason="rode os notebooks 00 a 06 antes")
def test_classificador_reproduz_as_regioes_das_estacoes():
    from src.model.regioes import carregar, classificar

    modelo, nomes = carregar()
    estacoes = pd.read_csv(ESTACOES_REGIOES, sep=";").sample(200, random_state=0)
    acertos = [
        classificar(r.lat, r.lng, modelo, nomes).regiao == r.regiao for r in estacoes.itertuples()
    ]
    assert np.mean(acertos) > 0.97


@pytest.mark.skipif(not MODELO_CLASSIFICADOR.exists(), reason="rode os notebooks 00 a 06 antes")
def test_posicao_fora_da_area_e_recusada():
    from src.model.regioes import carregar, classificar

    modelo, nomes = carregar()
    r = classificar(39.95, -75.17, modelo, nomes)
    assert r.regiao is None and r.situacao == "fora da área de operação"
