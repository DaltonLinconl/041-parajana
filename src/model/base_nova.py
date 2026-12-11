"""Processamento de uma base de viagens nova com a mesma estrutura da base de treino.

Repete, num só lugar, o caminho que os notebooks 02, 03 e 06 fazem com maio de 2023:

1. lê um ou mais CSV (ou um ZIP com os CSV) do Citi Bike System Data;
2. aplica as mesmas regras de limpeza do notebook 02;
3. agrega as viagens por estação como no notebook 03;
4. classifica cada estação numa região com o classificador gravado no notebook 06;
5. compara o resultado com a linha de base (PSI e estações novas), como na seção de
   monitoramento do notebook 06.

O modelo **não** é retreinado aqui: a base nova é lida através das regiões que já existem.
"""

from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from src.config import (
    COLS_DATA,
    DTYPES_BRUTO,
    DURACAO_MAX_MIN,
    DURACAO_MIN_MIN,
    ESTACOES_OPERACIONAIS,
    LAT_MAX,
    LAT_MIN,
    LINHA_DE_BASE,
    LNG_MAX,
    LNG_MIN,
    MOVIMENTO_MIN_POR_DIA,
)
from src.model.geo import projetar_km
from src.model.monitoramento import PSI_ALERTA, leitura_psi, psi
from src.model.regioes import classificar_lote

#: Colunas da base de viagens que o processamento usa (as 13 do formato de 2021, menos os
#: códigos de estação, que são 1:1 com o nome).
COLUNAS_OBRIGATORIAS = [
    "ride_id",
    "rideable_type",
    "started_at",
    "ended_at",
    "start_station_name",
    "end_station_name",
    "start_lat",
    "start_lng",
    "end_lat",
    "end_lng",
    "member_casual",
]

#: Gatilho de retreino (docs/implantacao.md): mais que isto de estações novas.
ESTACOES_NOVAS_MAX = 0.05
#: Se mais que isto das estações tem origem e nenhum destino, faltam partes do mês (com o
#: mês completo de maio/2023 é 0%; só com a parte 1, 1,3%).
SEM_DESTINO_MAX = 0.005


class BaseInvalida(ValueError):
    """A base enviada não tem a estrutura esperada."""


@dataclass
class Resultado:
    estacoes: pd.DataFrame
    perfil: pd.DataFrame
    limpeza: pd.DataFrame
    periodo: str
    viagens_lidas: int
    viagens_validas: int
    psi: float
    leitura_psi: str
    pct_estacoes_novas: float
    pct_sem_destino: float
    alertas: list[str] = field(default_factory=list)


# --------------------------------------------------------------------------- #
# Leitura
# --------------------------------------------------------------------------- #


def _ler_csv(arquivo) -> pd.DataFrame:
    # um arquivo de upload pode ter sido lido numa execução anterior da página
    if hasattr(arquivo, "seek"):
        arquivo.seek(0)
    try:
        cabecalho = pd.read_csv(arquivo, nrows=0).columns
    except (pd.errors.EmptyDataError, UnicodeDecodeError) as erro:
        raise BaseInvalida(
            f"não consegui ler {getattr(arquivo, 'name', arquivo)}: {erro}"
        ) from erro
    faltam = [c for c in COLUNAS_OBRIGATORIAS if c not in cabecalho]
    if faltam:
        raise BaseInvalida(
            f"o arquivo {getattr(arquivo, 'name', arquivo)} não tem as colunas: {', '.join(faltam)}"
        )
    if hasattr(arquivo, "seek"):
        arquivo.seek(0)
    return pd.read_csv(
        arquivo,
        usecols=COLUNAS_OBRIGATORIAS,
        dtype={k: v for k, v in DTYPES_BRUTO.items() if k in COLUNAS_OBRIGATORIAS},
        parse_dates=COLS_DATA,
    )


def ler_viagens(arquivos) -> pd.DataFrame:
    """Lê CSV e ZIP (com CSV dentro) e junta tudo numa tabela só.

    `arquivos` pode ter caminhos ou arquivos já abertos (como os do upload do Streamlit).
    """
    partes = []
    for arquivo in arquivos:
        nome = str(getattr(arquivo, "name", arquivo)).lower()
        if nome.endswith(".zip"):
            with zipfile.ZipFile(arquivo) as zf:
                membros = [
                    m
                    for m in zf.namelist()
                    if m.lower().endswith(".csv")
                    and not Path(m).name.startswith("._")
                    and "__macosx" not in m.lower()
                ]
                if not membros:
                    raise BaseInvalida(f"o ZIP {nome} não tem nenhum CSV")
                for m in membros:
                    with zf.open(m) as f:
                        partes.append(_ler_csv(f))
        elif nome.endswith(".csv"):
            partes.append(_ler_csv(arquivo))
        else:
            raise BaseInvalida(f"formato não suportado: {nome} (envie CSV ou ZIP)")
    if not partes:
        raise BaseInvalida("nenhum arquivo enviado")
    return pd.concat(partes, ignore_index=True)


# --------------------------------------------------------------------------- #
# Limpeza (as mesmas regras do notebook 02)
# --------------------------------------------------------------------------- #


def limpar(viagens: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """Aplica as regras do notebook 02 e devolve (viagens limpas, registro, período).

    O período é o mês em que começa a maior parte das viagens: as viagens iniciadas em outro
    mês (que só terminaram neste) saem, como a regra 2 fez com maio de 2023.
    """
    registro = []
    total = len(viagens)

    def aplicar(df, regra, manter):
        antes = len(df)
        df = df.loc[manter]
        registro.append({"regra": regra, "removidas": antes - len(df), "depois": len(df)})
        return df

    df = aplicar(viagens, "1. viagem repetida (mesmo ride_id)", ~viagens["ride_id"].duplicated())
    mes = df["started_at"].dt.to_period("M")
    periodo = mes.mode().iloc[0]
    df = aplicar(df, f"2. início em {periodo}", mes == periodo)
    df = aplicar(
        df,
        "3. com estação de origem e de destino",
        df["start_station_name"].notna() & df["end_station_name"].notna(),
    )
    dentro = (
        df["start_lat"].between(LAT_MIN, LAT_MAX)
        & df["start_lng"].between(LNG_MIN, LNG_MAX)
        & df["end_lat"].between(LAT_MIN, LAT_MAX)
        & df["end_lng"].between(LNG_MIN, LNG_MAX)
    )
    df = aplicar(df, "4. coordenadas na área de operação", dentro)
    duracao = (df["ended_at"] - df["started_at"]).dt.total_seconds() / 60
    df = aplicar(
        df, "5. duração de 1 min a 24 h", duracao.between(DURACAO_MIN_MIN, DURACAO_MAX_MIN)
    )
    operacional = df["start_station_name"].isin(ESTACOES_OPERACIONAIS) | df[
        "end_station_name"
    ].isin(ESTACOES_OPERACIONAIS)
    df = aplicar(df, "6. sem estação de oficina ou depósito", ~operacional)

    df = df.copy()
    df["duracao_min"] = (df["ended_at"] - df["started_at"]).dt.total_seconds() / 60
    limpeza = pd.DataFrame(registro)
    limpeza["pct_removido"] = limpeza["removidas"] / max(total, 1)
    return df, limpeza, str(periodo)


# --------------------------------------------------------------------------- #
# Agregação por estação (o mesmo que o notebook 03)
# --------------------------------------------------------------------------- #


def agregar_estacoes(viagens: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Uma linha por estação, com posição, origens, destinos, movimento, saldo e perfil.

    Devolve também a fração de estações com origem e nenhum destino antes das regras 8 e 9:
    acima de 0,5% é sinal de que faltam partes do mês (elas são cortadas pela estação de destino).
    """
    saidas = viagens.rename(
        columns={"start_station_name": "estacao", "start_lat": "lat", "start_lng": "lng"}
    )
    chegadas = viagens.rename(
        columns={"end_station_name": "estacao", "end_lat": "lat", "end_lng": "lng"}
    )
    posicao = (
        pd.concat([saidas[["estacao", "lat", "lng"]], chegadas[["estacao", "lat", "lng"]]])
        .groupby("estacao")[["lat", "lng"]]
        .median()
    )
    perfil = saidas.groupby("estacao").agg(
        origens=("estacao", "size"),
        pct_membros=("member_casual", lambda s: (s == "member").mean()),
        pct_eletricas=("rideable_type", lambda s: (s == "electric_bike").mean()),
        duracao_mediana_min=("duracao_min", "median"),
    )
    destinos = chegadas.groupby("estacao").size().rename("destinos")

    estacoes = posicao.join(perfil).join(destinos)
    estacoes[["origens", "destinos"]] = estacoes[["origens", "destinos"]].fillna(0).astype(int)
    estacoes["movimento"] = estacoes["origens"] + estacoes["destinos"]
    estacoes["saldo"] = estacoes["origens"] - estacoes["destinos"]

    com_origem = estacoes["origens"] > 0
    pct_sem_destino = float(
        (com_origem & (estacoes["destinos"] == 0)).sum() / max(com_origem.sum(), 1)
    )

    # regras 8 e 9 do notebook 03
    dias = viagens["started_at"].dt.normalize().nunique()
    estacoes = estacoes[com_origem]
    estacoes = estacoes[estacoes["movimento"] >= MOVIMENTO_MIN_POR_DIA * dias]
    estacoes = estacoes.reset_index()
    estacoes["x_km"], estacoes["y_km"] = projetar_km(estacoes["lat"], estacoes["lng"])
    return estacoes, pct_sem_destino


# --------------------------------------------------------------------------- #
# Classificação e comparação com a linha de base
# --------------------------------------------------------------------------- #


def perfil_por_regiao(estacoes: pd.DataFrame, nomes: dict[str, str]) -> pd.DataFrame:
    g = estacoes.groupby("regiao")
    perfil = pd.DataFrame(
        {
            "nome": pd.Series(nomes),
            "estacoes": g.size(),
            "movimento": g["movimento"].sum(),
            "saldo": g["saldo"].sum(),
            "movimento_por_estacao": g["movimento"].median(),
            "pct_eletricas": g["pct_eletricas"].median(),
        }
    ).dropna(subset=["estacoes"])
    perfil["estacoes"] = perfil["estacoes"].astype(int)
    perfil["pct_estacoes"] = perfil["estacoes"] / perfil["estacoes"].sum()
    perfil["pct_movimento"] = perfil["movimento"] / perfil["movimento"].sum()
    perfil["saldo_pct_movimento"] = perfil["saldo"] / perfil["movimento"]
    perfil.index.name = "regiao"
    return perfil


def processar(
    arquivos, modelo, nomes: dict[str, str], linha_de_base: dict | None = None
) -> Resultado:
    """Leitura → limpeza → estações → regiões → comparação com a linha de base."""
    if linha_de_base is None:
        linha_de_base = json.loads(Path(LINHA_DE_BASE).read_text(encoding="utf-8"))

    viagens = ler_viagens(arquivos)
    lidas = len(viagens)
    viagens, limpeza, periodo = limpar(viagens)
    if viagens.empty:
        raise BaseInvalida("nenhuma viagem sobrou depois da limpeza")
    estacoes, pct_sem_destino = agregar_estacoes(viagens)
    if estacoes.empty:
        raise BaseInvalida("nenhuma estação tem movimento suficiente no período")

    classes = classificar_lote(estacoes["lat"], estacoes["lng"], modelo, nomes)
    estacoes = pd.concat([estacoes, classes], axis=1)
    conhecidas = set(linha_de_base["nomes_estacoes"])
    estacoes["estacao_nova"] = ~estacoes["estacao"].isin(conhecidas)

    validas = estacoes.dropna(subset=["regiao"])
    perfil = perfil_por_regiao(validas, nomes)
    valor_psi = psi(pd.Series(linha_de_base["pct_movimento"]), perfil["pct_movimento"])
    pct_novas = float(estacoes["estacao_nova"].mean())

    alertas = []
    if pct_sem_destino > SEM_DESTINO_MAX:
        alertas.append(
            f"{pct_sem_destino:.1%} das estações têm saídas e nenhuma chegada: parece que faltam "
            "partes do mês (o Citi Bike divide o mês pela estação de destino). Envie todas as "
            "partes para o saldo ficar certo."
        )
    if valor_psi >= PSI_ALERTA:
        alertas.append(
            f"PSI {valor_psi:.3f}: a divisão do movimento entre as regiões mudou muito em relação "
            "à linha de base. Gatilho de retreino (docs/implantacao.md)."
        )
    if pct_novas > ESTACOES_NOVAS_MAX:
        alertas.append(
            f"{pct_novas:.1%} das estações não existiam na linha de base (limite de "
            f"{ESTACOES_NOVAS_MAX:.0%}). Gatilho de retreino (docs/implantacao.md)."
        )

    return Resultado(
        estacoes=estacoes,
        perfil=perfil,
        limpeza=limpeza,
        periodo=periodo,
        viagens_lidas=lidas,
        viagens_validas=len(viagens),
        psi=valor_psi,
        leitura_psi=leitura_psi(valor_psi),
        pct_estacoes_novas=pct_novas,
        pct_sem_destino=pct_sem_destino,
        alertas=alertas,
    )
