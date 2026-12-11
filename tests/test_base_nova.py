"""Processamento de uma base nova: mesmas regras de limpeza, agregação e classificação."""

import io
import zipfile

import pandas as pd
import pytest

from src.config import ESTACOES_REGIOES, MODELO_CLASSIFICADOR
from src.model.base_nova import BaseInvalida, agregar_estacoes, ler_viagens, limpar

COLUNAS = [
    "ride_id", "rideable_type", "started_at", "ended_at", "start_station_name",
    "start_station_id", "end_station_name", "end_station_id", "start_lat", "start_lng",
    "end_lat", "end_lng", "member_casual",
]  # fmt: skip


def _viagem(i, origem, destino, inicio="2023-06-10 08:00:00", minutos=10, tipo="classic_bike"):
    (o_nome, o_lat, o_lng), (d_nome, d_lat, d_lng) = origem, destino
    fim = pd.Timestamp(inicio) + pd.Timedelta(minutes=minutos)
    return [f"r{i}", tipo, inicio, str(fim), o_nome, "1.10", d_nome, "2.20",
            o_lat, o_lng, d_lat, d_lng, "member"]  # fmt: skip


A = ("Estação A", 40.7580, -73.9855)
B = ("Estação B", 40.6720, -73.9770)


def _csv(linhas, nome="junho.csv"):
    buf = io.BytesIO(pd.DataFrame(linhas, columns=COLUNAS).to_csv(index=False).encode())
    buf.name = nome
    return buf


def test_limpeza_aplica_as_regras_do_notebook_02():
    linhas = [_viagem(i, A, B) for i in range(10)]
    linhas.append(_viagem(10, A, B, inicio="2023-05-31 23:50:00"))  # começou no mês anterior
    linhas.append(_viagem(11, A, ("", None, None)))  # sem estação de destino
    linhas.append(_viagem(12, A, ("Estação X", 0.0, 0.0)))  # coordenada (0, 0)
    linhas.append(_viagem(13, A, B, minutos=0.5))  # menos de 1 minuto
    linhas.append(_viagem(14, A, ("Shop Morgan", 40.71, -73.93)))  # oficina
    linhas.append(_viagem(0, A, B))  # ride_id repetido
    viagens = ler_viagens([_csv(linhas)])
    limpas, registro, periodo = limpar(viagens)
    assert periodo == "2023-06"
    assert len(limpas) == 10
    assert registro["removidas"].tolist() == [1, 1, 1, 1, 1, 1]


def test_agregacao_conta_origens_destinos_e_saldo():
    linhas = [_viagem(i, A, B) for i in range(30)] + [_viagem(100 + i, B, A) for i in range(20)]
    limpas, _, _ = limpar(ler_viagens([_csv(linhas)]))
    estacoes, sem_destino = agregar_estacoes(limpas)
    e = estacoes.set_index("estacao")
    assert e.loc["Estação A", ["origens", "destinos", "saldo"]].tolist() == [30, 20, 10]
    assert e.loc["Estação B", ["origens", "destinos", "saldo"]].tolist() == [20, 30, -10]
    assert sem_destino == 0


def test_le_csv_dentro_de_zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("mes/parte_1.csv", _csv([_viagem(1, A, B)]).getvalue())
        zf.writestr("mes/parte_2.csv", _csv([_viagem(2, B, A)]).getvalue())
        zf.writestr("__MACOSX/mes/._parte_1.csv", b"lixo")
    buf.seek(0)
    buf.name = "junho.zip"
    assert len(ler_viagens([buf])) == 2


def test_base_sem_as_colunas_e_recusada():
    buf = io.BytesIO(b"data;estacao\n2023-06-01;X\n")
    buf.name = "outra.csv"
    with pytest.raises(BaseInvalida, match="não tem as colunas"):
        ler_viagens([buf])


@pytest.mark.skipif(not MODELO_CLASSIFICADOR.exists(), reason="rode os notebooks 00 a 06 antes")
def test_processar_coloca_estacoes_conhecidas_na_regiao_certa():
    from src.model.base_nova import processar
    from src.model.regioes import carregar

    modelo, nomes = carregar()
    ref = pd.read_csv(ESTACOES_REGIOES, sep=";").sample(40, random_state=0).reset_index(drop=True)
    pares = [(r.estacao, r.lat, r.lng) for r in ref.itertuples()]
    linhas, i = [], 0
    for dia in range(1, 31):  # cada estação com 2 movimentos por dia (regra 9)
        for k, origem in enumerate(pares):
            destino = pares[(k + 1) % len(pares)]
            linhas.append(_viagem(i, origem, destino, inicio=f"2023-06-{dia:02d} 08:00:00"))
            i += 1
    r = processar([_csv(linhas)], modelo, nomes)
    juntos = r.estacoes.merge(ref[["estacao", "regiao"]], on="estacao", suffixes=("", "_ref"))
    assert len(juntos) == 40
    assert (juntos["regiao"] == juntos["regiao_ref"]).mean() > 0.95
    assert r.pct_estacoes_novas == 0
    assert set(r.perfil.index) <= set(nomes)
